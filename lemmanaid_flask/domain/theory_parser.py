import re

from isabelle_connector.isabelle_types import Theory


def pretty_type(typ: str) -> str:
    return typ.replace("\\<Rightarrow>", "→")


def thy_from_text(theory_text: str, working_directory: str) -> Theory:
    if not isinstance(theory_text, str) or not theory_text.strip():
        raise ValueError("Theory text must be a non-empty string")

    text_wo_comments = re.sub(r"\(\*.*?\*\)", "", theory_text, flags=re.DOTALL)
    match = re.search(
        r"^\s*theory\s+([A-Za-z][A-Za-z0-9_']*)\b",
        text_wo_comments,
        flags=re.MULTILINE,
    )
    if not match:
        raise ValueError("Could not find Isabelle theory header: expected `theory <Name>`")

    theory_name = match.group(1)

    body_match = re.search(
        r"\bbegin\b(.*)\bend\b\s*$",
        theory_text,
        flags=re.DOTALL,
    )
    queries = [body_match.group(1).strip()] if body_match and body_match.group(1).strip() else []

    return Theory(
        name=theory_name,
        working_directory=working_directory,
        queries=queries,
    )


def consts_of_theory(src_theory: Theory) -> Theory:
    safe_name = re.sub(r"\W+", "_", src_theory.name).strip("_") or "Theory"
    extract_thy_name = f"Extract_Consts_{safe_name}"
    query = r"""
        let
            val {constants, ...} = Consts.dest (Sign.consts_of @{theory});
            val tconsts = map (fn (name, (typ, trm)) => (name, typ)) constants
        in
            tconsts
        end
    """
    return Theory(
        name=extract_thy_name,
        working_directory=src_theory.working_directory,
        session=src_theory.session,
        imports=[src_theory.name],
        queries=[f"ML\\<open>\n{query}\n\\<close>\n"],
        is_temp=True,
    )
