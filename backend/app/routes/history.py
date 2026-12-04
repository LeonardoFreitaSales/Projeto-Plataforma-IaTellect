import json
from app.config import HISTORY_LIMIT
from app.permissions import can_manage_turma


def history(ctx):
    try:
        number = float(ctx.q("limit") or 50)
    except ValueError:
        number = 50.0
    limit = 50 if number != number else int(max(1, min(HISTORY_LIMIT, number)))
    scoped = ctx.user["role"] == "professor"
    result = []
    for row in ctx.conn.execute("SELECT * FROM history ORDER BY createdAt DESC, rowid DESC LIMIT ?",
                                (HISTORY_LIMIT if scoped else limit,)):
        item = dict(row)
        try:
            item["changes"] = json.loads(item["changes"]) if item.get("changes") else []
        except ValueError:
            item["changes"] = []
        if item["entity"] == "policy":
            item["changes"] = [c for c in item["changes"] if c.get("field") != "source"]
        result.append(item)
    if scoped:
        allowed = professor_history_filter(ctx.conn, ctx.user)
        result = [item for item in result if allowed(item)][:limit]
    return result


def professor_history_filter(conn, user):
    """Professor vê o que ele mesmo fez e o que diz respeito às matérias e turmas que gerencia."""
    discipline_ids = {r["id"] for r in conn.execute("SELECT id FROM disciplines WHERE ownerId = ?", (user["id"],))}
    turma_ids = {t["id"] for t in conn.execute("SELECT * FROM turmas") if can_manage_turma(conn, user, t)}
    matricula_ids = {r["id"] for r in conn.execute("SELECT id, turmaId FROM matriculas") if r["turmaId"] in turma_ids}

    def allowed(item):
        if item["authorId"] == user["id"]:
            return True
        entity, entity_id = item["entity"], item["entityId"]
        if entity == "discipline":
            return entity_id in discipline_ids
        if entity == "policy":
            # Uma transferência pode incluir dados anteriores da disciplina de origem.
            if item["action"] == "updated" and any(c.get("field") == "disciplineId" for c in item["changes"]):
                return False
            return item.get("scopeDisciplineId") in discipline_ids
        if entity == "turma":
            return entity_id in turma_ids
        if entity == "matricula":
            return entity_id in matricula_ids
        return False

    return allowed
