from aegis.config.settings import Settings
from aegis.crawler.scope import Scope
from aegis.recon.subdomains import SubdomainEnumerator


def test_subdomain_candidate_rejects_noise() -> None:
    enumerator = SubdomainEnumerator(Settings(), Scope.from_target("uinkhas.ac.id"))
    assert enumerator._normalize_candidate("mail-script.js", "uinkhas.ac.id") is None


def test_subdomain_candidate_accepts_in_scope_domain() -> None:
    enumerator = SubdomainEnumerator(Settings(), Scope.from_target("uinkhas.ac.id"))
    assert enumerator._normalize_candidate("www.uinkhas.ac.id", "uinkhas.ac.id") == "www.uinkhas.ac.id"
