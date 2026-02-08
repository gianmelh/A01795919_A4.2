"""
p3_statistics.py
Ejercicio de Programación 3 - Count Words

Cuenta palabras distintas y su frecuencia, valida resultados contra
archivos esperados y genera un reporte de pruebas.
"""

from pathlib import Path
from typing import Dict, List, Tuple


def normalize_token(token: str) -> str:
    """Normaliza un token eliminando caracteres no alfabéticos."""
    return "".join(char for char in token.lower() if char.isalpha())


def merge_grand_total(tokens: List[str]) -> List[str]:
    """Une 'grand' + 'total' en un solo token 'grand total'."""
    merged: List[str] = []
    i = 0
    while i < len(tokens):
        if i + 1 < len(tokens) and tokens[i] == "grand" and tokens[i + 1] == "total":
            merged.append("grand total")
            i += 2
        else:
            merged.append(tokens[i])
            i += 1
    return merged


def read_words(file_path: Path) -> List[str]:
    """Lee y normaliza palabras desde un archivo."""
    content = file_path.read_text(encoding="utf-8").split()
    tokens = [normalize_token(token) for token in content]
    tokens = [token for token in tokens if token]
    return merge_grand_total(tokens)


def count_words(words: List[str]) -> Dict[str, int]:
    """Cuenta la frecuencia de cada palabra."""
    frequencies: Dict[str, int] = {}
    for word in words:
        frequencies[word] = frequencies.get(word, 0) + 1
    return frequencies


def format_results(freqs: Dict[str, int]) -> str:
    """Genera el texto de resultados."""
    lines = []
    total = sum(freqs.values())

    for word in sorted(freqs):
        lines.append(f"{word}: {freqs[word]}")

    lines.append(f"\ngrand total: {total}")
    return "\n".join(lines)


def compare_results(generated: Path, expected: Path) -> Tuple[bool, str]:
    """Compara archivo generado contra esperado."""
    gen_lines = set(generated.read_text(encoding="utf-8").splitlines())
    exp_lines = set(expected.read_text(encoding="utf-8").splitlines())

    missing = exp_lines - gen_lines
    extra = gen_lines - exp_lines

    if not missing and not extra:
        return True, "OK"

    report = []
    if missing:
        report.append(f"Faltan palabras ({len(missing)}): {', '.join(sorted(missing))}")
    if extra:
        report.append(f"Sobran palabras ({len(extra)}): {', '.join(sorted(extra))}")

    return False, " | ".join(report)


def process_case(case_file: Path, data_dir: Path, results_dir: Path) -> Tuple[bool, str]:
    """Procesa un caso de prueba."""
    words = read_words(case_file)
    freqs = count_words(words)

    out_file = results_dir / f"{case_file.stem}.out.txt"
    out_file.write_text(format_results(freqs), encoding="utf-8")

    expected_file = data_dir / f"{case_file.stem}.Results.txt"
    return compare_results(out_file, expected_file)


def main() -> None:
    """Función principal."""
    base_dir = Path(__file__).resolve().parents[1]
    data_dir = base_dir / "data"
    results_dir = base_dir / "results"
    results_dir.mkdir(exist_ok=True)

    cases = sorted(data_dir.glob("TC*.txt"))
    passed = 0
    failed = 0
    report_lines = ["P3 - Test Report"]

    for case in cases:
        ok, message = process_case(case, data_dir, results_dir)
        if ok:
            print(f"PASS: {case.name}")
            passed += 1
        else:
            print(f"FAIL: {case.name}")
            failed += 1
            report_lines.append(f"{case.stem}: FAIL - {message}")

    report_lines.insert(1, f"Total: {len(cases)}")
    report_lines.insert(2, f"Passed: {passed}")
    report_lines.insert(3, f"Failed: {failed}")

    (results_dir / "test_report.txt").write_text(
        "\n".join(report_lines),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
