"""Cenu un datumu pieraksts latviski. Izmanto gan lapa, gan MCP serveris."""

NEDELAS_DIENAS = ["pirmdiena", "otrdiena", "trešdiena", "ceturtdiena",
                  "piektdiena", "sestdiena", "svētdiena"]


def eur(centi):
    return f"{centi / 100:.2f} €".replace(".", ",")


def diena_vardiem(d):
    return f"{NEDELAS_DIENAS[d.weekday()]}, {d:%d.%m.%Y}."


def laiks(t):
    return f"{t:%H:%M}"
