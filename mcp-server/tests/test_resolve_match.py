# resolve_product_keyword 의 판정 세 갈래(exact · candidates · none)를 가짜 DB 로 고정한다
"""왜 이 시험인가 (2026-12-04, 포털 71 — 온톨로지 입구 PLAN §9 · §11).

예전에는 이름이 일부만 맞아도 후보의 첫 줄을 status 'resolved' 로 냈다('폴드' → 폴드 하나를 말없이 골랐다). 포털 온톨로지 입구는
이 도구를 판정 입구로 쓴다 — 정본 허브 object_resolve 처럼 하나로 확정(exact) · 여럿(candidates — 고르지 않고 사람에게 묻게) ·
없음(none) 을 가려야 한다.
"""
import asyncio
import contextlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class _Res:
    def __init__(self, rows=None):
        self._rows = rows or []

    def mappings(self):
        return self

    def all(self):
        return self._rows


class _DB:
    """카탈로그 이름 질의(AS exact)와 코드 질의(false AS exact)만 받는다 — 건수는 따로 막는다."""

    def __init__(self, catalog, by_code=()):
        self.catalog, self.by_code = catalog, {r["code"]: r for r in by_code}

    async def execute(self, stmt, params=None):
        sql = str(stmt)
        if "false AS exact" in sql:
            return _Res([dict(self.by_code[c]) for c in params["codes"] if c in self.by_code])
        if "AS exact" in sql:
            return _Res([dict(r) for r in self.catalog])
        raise AssertionError(f"예상 못 한 SQL: {sql[:80]}")


def _row(code, exact, name=None, tagged=10):
    return {"code": code, "name_en": name or f"Galaxy {code}", "name_ko": None, "brand": "samsung",
            "category": "phone", "tagged_count": tagged, "exact": exact}


def _resolve(monkeypatch, keyword, catalog, alias=(), by_code=(), plm=({}, [], 0)):
    from tools import query as Q

    @contextlib.asynccontextmanager
    async def session():
        yield _DB(catalog, by_code)

    async def hits(db, clause, params):
        return 7, True
    monkeypatch.setattr(Q, "get_db_session", session)
    monkeypatch.setattr(Q, "_keyword_hits", hits)
    monkeypatch.setattr(Q, "_matcher_codes", lambda kw: list(alias))
    monkeypatch.setattr(Q, "_plm_resolve", lambda kw: plm)
    monkeypatch.setattr(Q, "_name_route", lambda kw, code, via: {"matched_by": "marketing_name", "via": via})
    monkeypatch.setattr(Q, "_plm_caution_for", lambda kw, codes: None)
    return asyncio.run(Q.resolve_product_keyword_tool(keyword))


def test_one_exact_catalog_name_is_exact(monkeypatch):
    out = _resolve(monkeypatch, "Galaxy GZF8", [_row("GZF8", True), _row("GZF8U", False)])
    assert (out["match"], out["status"], out["resolved_code"], out["resolved_via"]) == ("exact", "resolved", "GZF8",
                                                                                         "catalog_name")


def test_partial_name_is_candidates_not_a_silent_pick(monkeypatch):
    """이름 일부만 맞으면 첫 줄을 고르지 않는다 — 후보만 주고 note 가 묻게 한다."""
    out = _resolve(monkeypatch, "폴드", [_row("GZF7", False), _row("GZF8", False)])
    assert (out["match"], out["status"], out["resolved_code"], out["resolved_via"]) == ("candidates", "candidates",
                                                                                         None, None)
    assert [c["code"] for c in out["candidates"]] == ["GZF7", "GZF8"] and out["candidates_truncated"] is False
    assert "GZF7" in out["note"] and "고르지 않았다" in out["note"]


def test_two_exact_names_are_candidates(monkeypatch):
    out = _resolve(monkeypatch, "Galaxy Buds", [_row("GB1", True), _row("GB2", True)])
    assert out["match"] == "candidates" and out["resolved_code"] is None


def test_alias_dictionary_one_product_is_exact_many_is_candidates(monkeypatch):
    one = _resolve(monkeypatch, "폴드8", [_row("GZF8", False)], alias=["GZF8"], by_code=[_row("GZF8", False)])
    assert (one["match"], one["resolved_code"], one["resolved_via"]) == ("exact", "GZF8", "alias")
    two = _resolve(monkeypatch, "S25 vs 폴드8", [], alias=["GS25", "GZF8"], by_code=[_row("GS25", False), _row("GZF8", False)])
    assert (two["match"], two["resolved_code"]) == ("candidates", None) and "별칭 사전" in two["note"]


def test_nothing_is_none_and_long_lists_say_they_were_cut(monkeypatch):
    none = _resolve(monkeypatch, "발열", [])
    assert (none["match"], none["status"], none["resolved_code"], none["candidates"]) == ("none", "no_catalog_match",
                                                                                           None, [])
    many = _resolve(monkeypatch, "갤럭시", [_row(f"G{i}", False) for i in range(6)])
    assert many["match"] == "candidates" and len(many["candidates"]) == 5 and many["candidates_truncated"] is True


def test_exact_but_untagged_keeps_the_verdict(monkeypatch):
    """확정은 됐지만 그 제품으로 태깅된 글이 0 — 판정은 exact, status 는 no_tagged_records(데이터 쪽 까닭)."""
    out = _resolve(monkeypatch, "폴드8", [], alias=["GZF8"], by_code=[_row("GZF8", False, tagged=0)])
    assert (out["match"], out["status"], out["resolved_code"]) == ("exact", "no_tagged_records", "GZF8")
