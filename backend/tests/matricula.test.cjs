const { test } = require("node:test");
const assert = require("node:assert/strict");
const { chromium, request } = require("playwright-core");

const origem = process.env.TEST_ORIGIN;
const professor = "Professor Teste";
const estudante = "Estudante <Exemplo> & 'Teste'";
const senha = "senha-teste-123";

async function prepararTurma(api) {
  const post = async (rota, data) => {
    const resposta = await api.post(rota, { data, failOnStatusCode: true });
    return resposta.json();
  };
  await post("/api/auth/login", { name: "admin", password: "admin-teste-123" });
  const docente = await post("/api/users", { name: professor, password: senha });
  const disciplina = await post("/api/disciplines", { name: "Estatística", ownerId: docente.id });
  const historia = await post("/api/disciplines", { name: "História", ownerId: docente.id });
  const turma = await post("/api/turmas", { name: "Turma piloto" });
  await api.put("/api/turmas/" + turma.id + "/disciplines/" + historia.id, { failOnStatusCode: true });
  await post("/api/policies", {
    disciplineId: historia.id, activityName: "Prova final", activityType: "prova",
    status: "permitido", details: "Indique a ferramenta utilizada",
  });
  await api.put("/api/turmas/" + turma.id + "/disciplines/" + disciplina.id, { failOnStatusCode: true });
  await post("/api/policies", {
    disciplineId: disciplina.id, activityName: "Avaliação <final>", activityType: "prova",
    status: "proibido", details: "Resolva sem assistência de IA",
  });
  await post("/api/policies", {
    disciplineId: disciplina.id, activityName: "Avaliação parcial", activityType: "prova",
    status: "permitido", details: "Confira os cálculos",
  });
}

async function entrar(pagina, nome, titulo = nome) {
  await pagina.locator("#login-identity").fill(nome);
  await pagina.locator("#login-password").fill(senha);
  await pagina.locator("#login-form [type=submit]").click();
  await pagina.locator("#view-root h1").filter({ hasText: titulo }).waitFor();
}

test("matrícula pendente, aprovação pelo professor e consulta à política", async (t) => {
  assert.ok(origem, "Execute o teste por executar_navegador.py");
  const api = await request.newContext({ baseURL: origem, extraHTTPHeaders: { Origin: origem } });
  try {
    await prepararTurma(api);
  } finally {
    await api.dispose();
  }
  const browser = await chromium.launch({ channel: process.env.BROWSER_CHANNEL || undefined });
  t.after(() => browser.close());
  const aluno = await browser.newPage({ colorScheme: "dark" });
  const docente = await browser.newPage();
  await aluno.goto(origem);
  await aluno.getByRole("heading", { level: 1, name: /Uso de IA/ }).waitFor();
  await aluno.getByRole("link", { name: "Entrar", exact: true }).click();
  await aluno.locator("#register-tab").waitFor();
  await aluno.locator("html[data-theme]").waitFor();
  assert.equal(await aluno.locator("html").getAttribute("data-theme"), "claro");
  await aluno.locator("#register-tab").click();
  await aluno.locator("#register-name").fill(estudante);
  await aluno.locator("#register-class").selectOption({ label: "Turma piloto" });
  await aluno.locator("#register-password").fill(senha);
  await aluno.locator("#register-form [type=submit]").click();
  await aluno.locator("#login-message").filter({ hasText: "solicitação" }).waitFor();
  await entrar(aluno, estudante, "Aguardando aprovação");
  await aluno.locator('[data-view="disciplines"]').click();
  await aluno.getByText("Nenhuma disciplina encontrada.", { exact: true }).waitFor();


  await aluno.locator("#assistant-toggle").click();
  await aluno.locator("#chat-input").fill("Posso usar IA na avaliação final?");
  await aluno.locator("#chat-form [type=submit]").click();
  await aluno.locator("#chat-log .message").filter({ hasText: "Não encontrei uma política" }).waitFor();
  await aluno.locator("#assistant-close").click();

  await docente.goto(origem + "/acesso.html");
  await entrar(docente, professor);
  await docente.locator('[data-view="classes"]').click();
  await docente.locator('[data-action="section"]').click();
  await docente.getByRole("button", { name: "Aprovar " + estudante, exact: true }).waitFor();
  assert.equal(await docente.locator("#modal-body [data-spw]").count(), 0);
  assert.equal(await docente.locator("#modal-body exemplo").count(), 0);
  await docente.getByRole("button", { name: "Aprovar " + estudante, exact: true }).click();
  await docente.getByRole("button", { name: "Mover " + estudante + " para não permitidos" }).waitFor();


  await aluno.locator("#assistant-toggle").click();
  await aluno.locator("#chat-input").fill("Posso usar IA na avaliação final?");
  await aluno.locator("#chat-form [type=submit]").click();
  await aluno.locator("#chat-log .message").filter({ hasText: /Avaliação <final>[\s\S]*Proibido[\s\S]*Resolva sem assistência de IA/ }).waitFor();
  const perguntar = async (texto) => {
    await aluno.locator("#chat-input").fill(texto);
    await aluno.locator("#chat-input").press("Enter");
  };
  await perguntar("avaliação");
  await aluno.getByRole("button", { name: "2. Estatística · Avaliação parcial" }).waitFor();
  await perguntar("3");
  await aluno.getByText(/Digite um número de 1 a 2/).waitFor();
  await perguntar("2");
  await aluno.locator("#chat-log .message").filter({ hasText: /Permitido[\s\S]*Confira os cálculos/ }).waitFor();
  await aluno.locator("#assistant-clear").click();
  await perguntar("2");
  await aluno.locator("#chat-log .message").filter({ hasText: "Não encontrei uma política" }).waitFor();
  await aluno.locator("#assistant-close").click();

  await aluno.locator("#assistant-toggle").click();
  for (const [pergunta, esperada] of [
    ["Avaliação parcial", "Confira os cálculos"],
    ["Posso usar IA na avaliação parcial de Estatística?", "Confira os cálculos"],
    ["Nessa mesma matéria, posso usar IA na prova final?", "Resolva sem assistência de IA"],
    ["E na prova final?", "Resolva sem assistência de IA"],
    ["Prova final de Estatística", "Resolva sem assistência de IA"],
    ["O professor deixa usar inteligência artificial na avaliação parcial de Estatística?", "Confira os cálculos"],
    ["E na prova final de História?", "Indique a ferramenta utilizada"],
  ]) {
    const respostas = aluno.locator("#chat-log .message:not(.user)");
    const anteriores = await respostas.count();
    await perguntar(pergunta);
    assert.ok((await respostas.nth(anteriores).innerText()).includes(esperada), pergunta);
  }
  await aluno.locator("#assistant-clear").click();
  await perguntar("E na prova final?");
  await aluno.getByRole("button", { name: /História · Prova final/ }).waitFor();
  await aluno.getByRole("button", { name: /Estatística · Avaliação <final>/ }).waitFor();
  await aluno.locator("#assistant-close").click();

  await aluno.locator("#assistant-toggle").click();
  await perguntar("Qual a previsão do tempo amanhã?");
  await aluno.getByText(/O assunto não corresponde à plataforma/).waitFor();
  await perguntar("Como aprovo uma matrícula?");
  await aluno.getByText(/A aprovação de matrículas exige/).waitFor();
  await perguntar("Onde vejo minhas disciplinas?");
  await aluno.getByRole("button", { name: "Abrir Disciplinas e políticas" }).click();
  await aluno.locator("#discipline-list").waitFor();
  await aluno.locator("#assistant-toggle").click();
  await perguntar("Qual é a minha turma?");
  await aluno.getByText("Turmas do seu perfil: Turma piloto").waitFor();
  await perguntar("Localize a turma piloto");
  await aluno.getByText("Turmas do seu perfil: Turma piloto").nth(1).waitFor();
  await perguntar("Localize a turma ausente");
  await aluno.getByText(/Não encontrei essa turma/).waitFor();
  await aluno.locator("#assistant-close").click();
  await aluno.locator('[data-view="responsible"]').click();
  for (const largura of [390, 1280]) {
    await aluno.setViewportSize({ width: largura, height: 900 });
    for (const tema of ["claro", "escuro"]) {
      await aluno.evaluate(t => { document.documentElement.dataset.theme = t; }, tema);
      await aluno.locator("#purpose").fill("Reflexão ".repeat(35));
      const previa = await aluno.locator("#preview").boundingBox();
      const baixar = await aluno.locator('[data-action="download"]').boundingBox();
      assert.ok(previa.y + previa.height <= baixar.y, "Prévia acima do botão");
    }
  }
  await aluno.locator("#assistant-toggle").click();
  await aluno.getByRole("button", { name: "Quais são minhas matérias?" }).click();
  await aluno.getByText(/Matérias disponíveis:.*Estatística.*História/).waitFor();
  await perguntar("Localize para mim e confirme se tem a matéria estatistica");
  await aluno.getByText(/Matéria encontrada: Estatística.*Turma piloto/).waitFor();
  await perguntar("Localize a matéria História");
  await aluno.getByText(/Matéria encontrada: História/).waitFor();
  const anteriores = await aluno.locator("#chat-log .message:not(.user)").count();
  await perguntar("E na prova final?");
  assert.match(await aluno.locator("#chat-log .message:not(.user)").nth(anteriores).innerText(), /História[\s\S]*Permitido/);
  await perguntar("Localize a matéria música");
  await aluno.getByText(/Nenhuma matéria correspondente/).waitFor();
  await aluno.locator("#assistant-close").click();
  const menu = aluno.locator("#mobile-menu");
  await menu.click();
  assert.equal(await menu.getAttribute("aria-expanded"), "false");
  await menu.press("Enter");
  assert.equal(await menu.getAttribute("aria-expanded"), "true");
  await aluno.setViewportSize({width:390,height:850});
  await menu.press("Enter");
  await aluno.locator("#dismiss-menu").press("Escape");
  assert.ok(await menu.evaluate(el => el === document.activeElement));
  assert.equal(await menu.getAttribute("aria-expanded"), "false");
  await aluno.setViewportSize({width:1280,height:850});
  const separador = aluno.locator("#sidebar-resize");
  await separador.press("Home");
  assert.equal(await separador.getAttribute("aria-valuenow"), "232");
  for (const tema of ["claro", "escuro"]) {
    await aluno.evaluate(t => {
      Object.assign(document.documentElement.dataset, {theme:t, motion:"reduzido", font:"maior"});
    }, tema);
    const caixa = await separador.boundingBox();
    await aluno.mouse.move(caixa.x + 5, caixa.y + 85);
    await aluno.mouse.down();
    await aluno.mouse.move(400, caixa.y + 85);
    await aluno.mouse.up();
    assert.equal(await separador.getAttribute("aria-valuenow"), "360");
    await separador.press("ArrowLeft");
    assert.equal(await separador.getAttribute("aria-valuenow"), "352");
  }
  await aluno.setViewportSize({width:390,height:850});
  assert.equal(await separador.isVisible(), false);
  await aluno.setViewportSize({width:1280,height:850});
  await aluno.locator("#assistant-toggle").click();
  for (const falhar of [false,true]) {
    let liberar;
    const espera = new Promise(resolve => { liberar = resolve; });
    await aluno.route("**/api/lia/consulta", async rota => {
      await espera;
      if (falhar) await rota.fulfill({status:503,json:{error:"Falha de teste"}});
      else await rota.continue();
    });
    await perguntar("Estatística");
    await aluno.getByText("Lia está digitando…").waitFor();
    liberar();
    await aluno.waitForFunction(() => !document.querySelector("#typing-status").textContent);
    if (falhar) await aluno.getByText("Falha de teste").waitFor();
    await aluno.unroute("**/api/lia/consulta");
  }
  assert.ok(await aluno.locator(".message.user .chat-sender").count());
  await aluno.locator("#assistant-close").click();
  await aluno.locator("#assistant-toggle").click();
  await aluno.route("**/api/lia/consulta", rota => rota.fulfill({json:{policies:[],total:0,podeReformular:true}}));
  await perguntar("primeira consulta");
  const anterioresGroq = aluno.locator("[data-reformular]");
  await anterioresGroq.first().waitFor();
  await perguntar("segunda consulta");
  await anterioresGroq.nth(1).waitFor();
  assert.ok(await anterioresGroq.first().isDisabled());
  await aluno.unroute("**/api/lia/consulta");
  await aluno.locator("#assistant-close").click();
  const consultas = [];
  aluno.on("request", requisicao => {
    const rota = new URL(requisicao.url()).pathname;
    if (rota.startsWith("/api/")) consultas.push(rota);
  });
  await aluno.locator('[data-view="responsible"]').click();
  await aluno.locator("#purpose").waitFor();
  assert.deepEqual(consultas, [], "A reflexão deve abrir sem consultar a API");
  await aluno.locator('[data-view="disciplines"]').click();
  await aluno.locator(".discipline-card").filter({ hasText: "Estatística" }).getByRole("button", { name: "Ver detalhes" }).click();
  const detalhes = aluno.locator("#app-modal");
  await detalhes.getByText("Avaliação <final>", { exact: true }).waitFor();
  await detalhes.getByText("Proibido", { exact: true }).waitFor();
  await detalhes.getByText(/Resolva sem assistência de IA/).waitFor();
  assert.deepEqual(consultas.sort(), ["/api/disciplines", "/api/policies"]);
});
