"""Il complemento oggetto e il determinante non sono una frase sconosciuta."""
from studio.services.oracle_porte_context import analyze


def test_object_and_indefinite_are_read():
    weight = analyze("assumono un altro peso.")
    assert weight["function"] == "predicate"
    assert weight["head"] == "assumere"
    questions = analyze("certe domande")
    assert questions["function"] == "nominal"
    assert questions["head"] == "domanda"
    account = analyze("il conto lasciato aperto")
    assert account["function"] == "nominal"
    assert account["head"] == "conto"
    bare = analyze("rivela.")
    assert bare["function"] == "predicate"
    assert bare["head"] == "rivelare"
    clause = analyze("restano dove erano.")
    assert clause["function"] == "unknown"
    place = analyze("occupano lo stesso posto.")
    assert place["function"] == "predicate"
    assert place["head"] == "occupare"
    wound = analyze("guariscono ogni ferita.")
    assert wound["function"] == "predicate"
    clitic = analyze("non si chiudono da soli.")
    assert clitic["function"] == "unknown"
