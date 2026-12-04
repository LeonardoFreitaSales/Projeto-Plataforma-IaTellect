import { request, escapeHtml as e } from "/js/api.js";
import { newPolicy } from "/js/nova-politica.js";
import { enableAuth } from "/js/acesso.js";
import {
  aiCheck,
  auditHistory,
  announcements,
  manageDisciplineForm,
  manageDiscipline,
  show,
} from "/js/painel.js";
import {
  configure,
  turmas,
  usuarios,
  minhaSenha,
  notify,
} from "/js/painel-disciplinas.js";
import {
  roles,
  levels,
  home,
  disciplineView,
  cards,
  reports,
  reflection,
  policyDetails,
  action,
} from "./vistas.js";

const $ = (selector) => document.querySelector(selector);
const root = $("#view-root");
const state = {
  user: null,
  disciplines: [],
  policies: [],
  turmas: [],
  dashboard: null,
};
let current = "home",
  revision = 0;
const draft = { purpose: "", review: "", checks: [] };
const available = (view) =>
  (view !== "users" || state.user.role === "admin") &&
  (!["reports", "history"].includes(view) || state.user.role !== "aluno");
const sections = {
  classes: ["Turmas e matrículas", "Consultar matrículas", turmas],
  users: [
    "Usuários e acessos",
    "Gerenciar professores e responsáveis",
    usuarios,
  ],
  announcements: ["Comunicados", "Gerenciar comunicados", announcements],
  history: ["Histórico", "Filtrar histórico", auditHistory],
};

function paintCards() {
  $("#discipline-list").innerHTML = cards(
    state,
    $("#search").value,
    $("#level").value,
  );
}
function declaration() {
  return [
    draft.purpose && "Utilizei IA para " + draft.purpose,
    draft.review && "Minha revisão: " + draft.review,
  ]
    .filter(Boolean)
    .join("\n");
}
function bindReflection() {
  $("#purpose").value = draft.purpose;
  $("#review").value = draft.review;
  $("#preview").textContent = declaration();
  for (const key of ["purpose", "review"])
    $("#" + key).oninput = (event) => {
      draft[key] = event.target.value;
      $("#preview").textContent = declaration();
    };
  root.querySelectorAll("[name=care]").forEach((box, i) => {
    box.checked = Boolean(draft.checks[i]);
    box.onchange = () => {
      draft.checks[i] = box.checked;
    };
  });
}
async function section(view) {
  const [title, label] = sections[view];
  let items;
  if (view === "classes")
    items = state.turmas.map((t) => [
      t.name,
      t.status
        ? "Matrícula · " + t.status
        : (t.pendentes || 0) + " matrícula(s) pendente(s)",
      t.disciplines.map((d) => d.name).join(" · "),
    ]);
  if (view === "users")
    items = (await request("/api/users")).map((u) => [u.name, roles[u.role]]);
  if (view === "history")
    items = (await request("/api/history")).map((h) => [
      h.summary || h.description || h.action,
      new Date(h.createdAt).toLocaleString("pt-BR"),
    ]);
  if (view === "announcements")
    items = (
      await request(
        "/api/announcements" + (state.user.role === "admin" ? "?all=true" : ""),
      )
    ).map((a) => [a.title, a.message, a.active ? "" : "Inativo"]);
  const button =
    view !== "announcements" || state.user.role === "admin"
      ? action("section", label, true)
      : "";
  return `<header class="page-head"><h1>${title}</h1><div class="page-actions">${button}</div></header><section class="grid two-col">${items.map(([title, detail, meta]) => `<article class="card card-pad"><h2>${e(title)}</h2><p>${e(detail)}</p><small>${e(meta)}</small></article>`).join("") || '<p class="records-empty">Nenhum registro disponível.</p>'}</section>`;
}

const viewResources = {
  home: ["dashboard", "disciplines", "turmas"],
  disciplines: ["disciplines", "policies"],
  reports: ["disciplines", "policies"],
  classes: ["turmas"],
};

async function navigate(view) {
  if (!available(view)) return;
  current = view;
  const ticket = ++revision;
  document.body.classList.remove("menu-open");
  atualizarMenu();
  document.querySelectorAll("[data-view]").forEach((b) => {
    const active = b.dataset.view === view;
    b.classList.toggle("active", active);
    if (active) b.setAttribute("aria-current", "page");
    else b.removeAttribute("aria-current");
    if (active)
      $("#assistant-context").textContent =
        "Nesta tela · " + b.textContent.trim();
  });
  root.textContent = "Carregando…";
  try {
    const resources = viewResources[view] || [];
    const entries = await Promise.all(resources.map(async key => [key, await request("/api/" + key)]));
    if (revision !== ticket) return;
    Object.assign(state, Object.fromEntries(entries));
    if (resources.includes("disciplines")) configure(state.user, state.disciplines);
    if (resources.includes("turmas")) {
      const pending = state.turmas.reduce((n, t) => n + (t.pendentes || 0), 0);
      $("[data-pending-count]").textContent = pending;
      $("[data-pending-count]").hidden = !pending;
    }
    if (view === "home" && state.user.role === "aluno" && !state.turmas.some(t => t.status === "aprovada")) {
      const pending = state.turmas.find(t => t.status === "pendente");
      if (pending) {
        root.innerHTML = `<h1>Aguardando aprovação</h1><p>Sua solicitação para ${e(pending.name)} está pendente.</p>`;
        return;
      }
      const all = await request("/api/public/turmas");
      if (revision !== ticket) return;
      const choices = all.filter(t => !state.turmas.some(m => m.id === t.id));
      root.innerHTML = "<h1>Você está sem turma ativa</h1>";
      if (!choices.length) {
        root.insertAdjacentHTML("beforeend", "<p>Nenhuma turma disponível. Consulte seu professor.</p>");
        return;
      }
      root.insertAdjacentHTML("beforeend", '<form><label>Turma disponível <select required></select></label> <button class="btn primary">Solicitar matrícula</button><p role="status"></p></form>');
      const form = root.querySelector("form");
      const select = form.querySelector("select");
      select.add(new Option("Selecione sua turma", ""));
      choices.forEach(t => select.add(new Option(t.name, t.id)));
      form.onsubmit = async event => {
        event.preventDefault();
        form.querySelector("button").disabled = true;
        try {
          await request("/api/turmas/" + encodeURIComponent(select.value) + "/enrollments", {method: "POST", body: "{}"});
          if (ticket === revision) await navigate("home");
        } catch (error) {
          form.querySelector("[role=status]").textContent = error.message;
          form.querySelector("button").disabled = false;
        }
      };
      return;
    }
    const markup = sections[view]
      ? await section(view)
      : { home, disciplines: disciplineView, reports, responsible: reflection }[
          view
        ](state);
    if (revision !== ticket) return;
    root.innerHTML = markup;
    if (view === "disciplines") {
      paintCards();
      $("#search").oninput = paintCards;
      $("#level").onchange = paintCards;
    }
    if (view === "responsible") bindReflection();
  } catch (error) {
    if (revision === ticket)
      root.innerHTML = `<p role="alert">${e(error.message)}</p>${action("retry", "Tentar novamente")}`;
  }
}
async function enter(user) {
  state.user = user;
  configure(user, []);
  document.body.classList.add("authenticated");
  $("#auth-screen").hidden = true;
  $("#app-shell").hidden = false;
  $("#assistant-toggle").hidden = false;
  $("#skip-link").href = "#main-content";
  $(".topbar-title span").textContent = user.name + " · " + roles[user.role];
  $(".avatar").textContent = user.name
    .split(/\s+/)
    .slice(0, 2)
    .map((s) => s[0])
    .join("")
    .toUpperCase();
  document.querySelectorAll("[data-view]").forEach((b) => {
    b.parentNode.hidden = !available(b.dataset.view);
  });
  await navigate("home");
  $("#main-content").focus();
}
document.querySelectorAll("[data-view]").forEach((b) => {
  b.onclick = () => navigate(b.dataset.view);
});
$("#app-modal").addEventListener("close", () => {
  if (state.user) navigate(current);
});
root.onclick = async (event) => {
  const key = event.target.closest("[data-action]")?.dataset.action;
  if (!key) return;
  const [op, id] = key.split(":");
  try {
    if (op === "details")
      show(
        state.disciplines.find((d) => d.id === id).name,
        policyDetails(state.policies.filter((p) => p.disciplineId === id)),
      );
    if (op === "manage") await manageDiscipline(id);
    if (op === "new-policy") newPolicy(state.user, state.disciplines);
    if (op === "new") manageDisciplineForm();
    if (op === "check") await aiCheck();
    if (op === "section") await sections[current][2]();
    if (op === "retry") await navigate(current);
    if (op === "disciplines") await navigate(op);
    if (op === "download") {
      if (!declaration())
        return notify("Preencha a finalidade ou a revisão antes de baixar.");
      const url = URL.createObjectURL(
        new Blob([declaration()], { type: "text/plain;charset=utf-8" }),
      );
      const link = document.createElement("a");
      link.href = url;
      link.download = "declaracao-de-uso.txt";
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }
  } catch (error) {
    notify(error.message);
  }
};
$("#logout-button").onclick = async () => {
  try {
    await request("/api/auth/logout", { method: "POST" });
    location.replace("/acesso.html");
  } catch (error) {
    notify(error.message);
  }
};
$("#change-password").onclick = minhaSenha;
$(".notification-button").onclick = () => navigate("announcements");
const compacto = matchMedia("(max-width: 820px)");
function atualizarMenu() {
  const aberto = compacto.matches ? document.body.classList.contains("menu-open") :
    !document.body.classList.contains("menu-minimizado");
  const controle = $("#mobile-menu");
  controle.setAttribute("aria-expanded", String(aberto));
  controle.setAttribute("aria-label", aberto ? "Minimizar menu" : "Expandir menu");
  $("#navigation-sidebar").inert = !aberto;
}
$("#mobile-menu").onclick = () => {
  document.body.classList.toggle(compacto.matches ? "menu-open" : "menu-minimizado");
  atualizarMenu();
  if (compacto.matches && document.body.classList.contains("menu-open")) $("#dismiss-menu").focus();
};
$("#dismiss-menu").onclick = () => {
  document.body.classList.remove("menu-open");
  atualizarMenu();
  $("#mobile-menu").focus();
};
compacto.addEventListener("change", atualizarMenu);
atualizarMenu();
const separador = $("#sidebar-resize");
function ajustarLargura(valor) {
  const largura = Math.max(232, Math.min(360, Math.round(valor)));
  $("#app-shell").style.setProperty("--sidebar-width", largura + "px");
  separador.setAttribute("aria-valuenow", largura);
  separador.setAttribute("aria-valuetext", largura + " pixels");
}
separador.onpointerdown = (event) => {
  if (event.button !== 0) return;
  separador.setPointerCapture(event.pointerId);
  separador.focus();
};
separador.onpointermove = (event) => {
  if (separador.hasPointerCapture(event.pointerId)) ajustarLargura(event.clientX);
};
separador.onkeydown = (event) => {
  const atual = Number(separador.getAttribute("aria-valuenow"));
  const valores = { ArrowLeft: atual - 8, ArrowRight: atual + 8, Home: 232, End: 360 };
  if (Object.hasOwn(valores, event.key)) {
    event.preventDefault();
    ajustarLargura(valores[event.key]);
  }
};
function digitando(ativo) {
  $("#typing-status").textContent = ativo ? "Lia está digitando…" : "";
}
function chat(open) {
  $("#assistant-panel").hidden = !open;
  $("#assistant-toggle").setAttribute("aria-expanded", String(open));
  (open ? $("#chat-input") : $("#assistant-toggle")).focus();
}
$("#assistant-toggle").onclick = () => chat($("#assistant-panel").hidden);
$("#assistant-close").onclick = () => chat(false);
let escolhasAtuais = null;
let disciplinaDaConversa = null;
let consultaAtual = 0;
$("#assistant-clear").onclick = () => {
  consultaAtual++;
  digitando(false);
  disciplinaDaConversa = null;
  escolhasAtuais = null;
  const aviso = document.createElement("p");
  aviso.textContent = "Conversa limpa.";
  $("#chat-log").replaceChildren(aviso);
  $(".send-button").disabled = false;
  $(".send-button").textContent = "➤";
  $(".send-button").setAttribute("aria-label", "Enviar mensagem");
  $("#chat-input").focus();
};
$(".lia-sugestoes").onclick = (event) => {
  const sugestao = event.target.closest("button");
  if (sugestao) {
    $("#chat-input").value = sugestao.textContent;
    $("#chat-form").requestSubmit();
  }
};
$("#chat-form").onsubmit = async (event) => {
  event.preventDefault();
  const input = $("#chat-input"),
    query = input.value.trim();
  if (!query || $(".send-button").disabled) return;
  function message(value, user = false) {
    const el = document.createElement("div");
    el.className = user ? "message user" : "message";
    const remetente = document.createElement("strong");
    remetente.className = "chat-sender";
    const icone = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    icone.setAttribute("class", "icon");
    icone.setAttribute("aria-hidden", "true");
    const desenho = document.createElementNS(icone.namespaceURI, "use");
    desenho.setAttribute("href", user ? "#icon-users" : "#icon-sparkles");
    icone.append(desenho);
    remetente.append(icone, user ? "Você" : "Lia");
    el.append(remetente, value);
    $("#chat-log").append(el);
    el.scrollIntoView({ block: "nearest" });
    return el;
  }
  message(query, true);
  input.value = "";
  if (escolhasAtuais && /^\d+$/.test(query)) {
    const botoes = escolhasAtuais.querySelectorAll("button");
    const escolhido = botoes[Number(query) - 1];
    if (escolhido) escolhido.click();
    else message("Digite um número de 1 a " + botoes.length + " ou faça uma nova busca.");
    return;
  }
  escolhasAtuais = null;
  for (const anterior of document.querySelectorAll("#chat-log [data-reformular]")) anterior.disabled = true;
  const consulta = ++consultaAtual;
  const enviar = $(".send-button");
  enviar.disabled = true;
  enviar.textContent = "…";
  enviar.setAttribute("aria-label", "Enviando mensagem");
  digitando(true);
  try {
    const { policies, total, podeReformular, message: orientacao, view, label, disciplineId } = await request("/api/lia/consulta", {
      method: "POST",
      body: JSON.stringify({ query, disciplineContext: disciplinaDaConversa }),
    });
    if (consulta !== consultaAtual) return;
    function mostrarPolitica(p) {
      disciplinaDaConversa = p.disciplineId;
      message([
        p.disciplineName + " · " + p.activityName,
        levels[p.status][0], p.conditions, p.details,
      ].filter(Boolean).join("\n"));
    }
    if (total === 0) {
      if (orientacao) {
        if (disciplineId) disciplinaDaConversa = disciplineId;
        const aviso = message(orientacao);
        if (view && available(view) && document.querySelector(`[data-view="${CSS.escape(view)}"]`)) {
          const abrir = document.createElement("button");
          abrir.type = "button";
          abrir.textContent = "Abrir " + label;
          abrir.onclick = () => {
            chat(false);
            navigate(view);
          };
          aviso.append(document.createElement("br"), abrir);
        }
        return;
      }
      const aviso = message("Não encontrei uma política correspondente. Tente o nome da disciplina ou da atividade.");
      if (podeReformular) {
        const botao = document.createElement("button");
        botao.type = "button";
        botao.dataset.reformular = "";
        botao.textContent = "Enviar esta pergunta à Groq para sugerir termos de busca";
        aviso.append(document.createElement("br"), botao);
        botao.onclick = async () => {
          if (consulta !== consultaAtual) return;
          digitando(true);
          botao.disabled = true;
          try {
            const sugestao = await request("/api/lia/reformular", {
              method: "POST", body: JSON.stringify({ query }),
            });
            if (consulta === consultaAtual) {
              message("Sugestão de busca da Groq: " + sugestao.query);
              if (!input.value) input.value = sugestao.query;
              input.focus();
            }
          } catch (erro) {
            if (consulta === consultaAtual) message(erro.message);
          } finally {
            if (consulta === consultaAtual) digitando(false);
            botao.disabled = consulta !== consultaAtual;
          }
        };
      }
    } else if (total === 1) {
      mostrarPolitica(policies[0]);
    } else {
      const escolhas = message("Encontrei " + total + " políticas. Clique em uma opção ou digite o número." +
        (total > policies.length ? " Para ver outras, refine a busca." : ""));
      escolhasAtuais = escolhas;
      for (const [indice, p] of policies.entries()) {
        const botao = document.createElement("button");
        botao.type = "button";
        botao.textContent = (indice + 1) + ". " + p.disciplineName + " · " + p.activityName;
        botao.onclick = () => mostrarPolitica(p);
        escolhas.append(document.createElement("br"), botao);
      }
    }
  } catch (error) {
    if (consulta === consultaAtual) message(error.message);
  } finally {
    if (consulta === consultaAtual) {
      enviar.disabled = false;
      enviar.textContent = "➤";
      enviar.setAttribute("aria-label", "Enviar mensagem");
    }
    if (consulta === consultaAtual) digitando(false);
  }
};
document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  if (!$("#assistant-panel").hidden) { chat(false); return; }
  if (compacto.matches && document.body.classList.contains("menu-open")) $("#mobile-menu").focus();
  document.body.classList.remove("menu-open");
  atualizarMenu();
});
enableAuth(enter);
$("#login-message").textContent = new URLSearchParams(location.search).has(
  "motivo",
)
  ? "Faça login para continuar."
  : "";
try {
  await enter(await request("/api/me"));
} catch (error) {
  if (error.status !== 401) $("#login-message").textContent = error.message;
}
