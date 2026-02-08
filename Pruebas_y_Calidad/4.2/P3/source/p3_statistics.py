"""
p3_statistics.py (P3 - Count Words)

Cuenta todas las palabras distintas en un archivo y su frecuencia (word count).
Genera resultados en consola y en un archivo WordCountResults.txt.

Extra para evidencia de pruebas:
- Si se ejecuta SIN parámetros, corre todos los casos TC*.txt dentro de /data,
  genera TC#.out.txt en /results y valida automáticamente contra TC#.Results.txt,
  dejando un reporte en results/test_report.txt.

Requisitos (Actividad 4.2 - Ejercicio 3):
- Invocación por línea de comandos con archivo como parámetro.
- Identificar palabras distintas y frecuencia.
- Manejar datos inválidos y continuar.
- Incluir tiempo de ejecución en consola y en archivo.
- Cumplir PEP8.
"""

from __future__ import annotations

import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple


WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
PAIR_RE = re.compile(r"^\s*(?P<word>.+?)\s*[:\t ]+\s*(?P<count>\d+)\s*$")
GRAND_TOTAL_RE = re.compile(
    r"^\s*grand\s+total\s*[:\t ]+\s*(?P<count>\d+)\s*$",
    re.IGNORECASE,
)


@dataclass
class ParseResult:
    """Resultado del parseo: conteo de palabras, total y tokens inválidos."""

    counts: Dict[str, int]
    grand_total: int
    invalid_tokens: List[str]


def normalize_word(word: str) -> str:
    """Normaliza palabras para conteo (case-insensitive)."""
    return word.lower()


def extract_words_and_invalids(text: str) -> Tuple[List[str], List[str]]:
    """
    Extrae palabras válidas e identifica tokens inválidos.

    - Palabras válidas: secuencias alfabéticas (permite apostrofe interno).
    - Tokens inválidos: piezas separadas por espacios que no contienen
      ninguna palabra válida.
    """
    tokens = text.split()
    valid_words: List[str] = []
    invalid_tokens: List[str] = []

    for token in tokens:
        matches = WORD_RE.findall(token)
        if not matches:
            invalid_tokens.append(token)
            continue
        for m in matches:
            valid_words.append(normalize_word(m))

    return valid_words, invalid_tokens


def count_words(words: Iterable[str]) -> Dict[str, int]:
    """Cuenta frecuencias de palabras."""
    counts: Dict[str, int] = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    return counts


def format_wordcount_results(
    counts: Dict[str, int],
    elapsed_seconds: float,
    invalid_tokens: List[str],
) -> str:
    """
    Genera el contenido del archivo WordCountResults.txt.

    Formato:
    - Se listan palabras en orden alfabético para ser determinista.
    - Al final incluye Grand Total y Tiempo.
    """
    lines: List[str] = []

    if invalid_tokens:
        joined = ", ".join(invalid_tokens)
        lines.append(f"AVISO: Se ignoraron tokens inválidos: {joined}")
        lines.append("")

    for word in sorted(counts.keys()):
        lines.append(f"{word}: {counts[word]}")

    grand_total = sum(counts.values())
    lines.append("")
    lines.append(f"Grand Total: {grand_total}")
    lines.append(f"Tiempo total de ejecución: {elapsed_seconds:.6f} s")

    return "\n".join(lines) + "\n"


def read_case_file(file_path: Path) -> ParseResult:
    """Lee archivo y regresa conteos + tokens inválidos."""
    content = file_path.read_text(encoding="utf-8", errors="replace").strip()
    if not content:
        raise ValueError(f"El archivo está vacío: {file_path}")

    words, invalids = extract_words_and_invalids(content)
    if not words:
        raise ValueError(f"No se encontraron palabras válidas en: {file_path}")

    counts = count_words(words)
    grand_total = sum(counts.values())
    return ParseResult(counts=counts, grand_total=grand_total, invalid_tokens=invalids)


def parse_results_file(text: str) -> Tuple[Dict[str, int], Optional[int]]:
    """
    Parsea un archivo de resultados (esperado o generado) para extraer:
    - pares palabra->conteo
    - grand total (si existe)
    """
    counts: Dict[str, int] = {}
    grand_total: Optional[int] = None

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        # Grand Total
        gt_match = GRAND_TOTAL_RE.match(line)
        if gt_match:
            grand_total = int(gt_match.group("count"))
            continue

        # Ignorar líneas informativas (AVISO, Tiempo, etc.)
        low = line.lower()
        if low.startswith("aviso:") or low.startswith("tiempo"):
            continue

        # Pares word: count
        pair = PAIR_RE.match(line)
        if pair:
            word = pair.group("word").strip()
            count = int(pair.group("count"))
            counts[normalize_word(word)] = count

    return counts, grand_total


def compare_results(out_text: str, expected_text: str) -> Tuple[bool, str]:
    """Compara el resultado generado vs el esperado, de forma robusta."""
    out_counts, out_gt = parse_results_file(out_text)
    exp_counts, exp_gt = parse_results_file(expected_text)

    missing: List[str] = []
    extra: List[str] = []
    diff_counts: List[str] = []

    # Comparar palabras
    for w, exp_c in exp_counts.items():
        if w not in out_counts:
            missing.append(w)
        elif out_counts[w] != exp_c:
            diff_counts.append(f"{w} (esperado {exp_c}, obtenido {out_counts[w]})")

    for w in out_counts:
        if w not in exp_counts:
            extra.append(w)

    # Comparar Grand Total si existe en expected
    gt_ok = True
    gt_msg = ""
    if exp_gt is not None:
        if out_gt is None:
            gt_ok = False
            gt_msg = "Falta 'Grand Total' en salida."
        elif out_gt != exp_gt:
            gt_ok = False
            gt_msg = f"Grand Total esperado {exp_gt}, obtenido {out_gt}."

    ok = (not missing) and (not extra) and (not diff_counts) and gt_ok

    details: List[str] = []
    if missing:
        details.append(f"Faltan palabras ({len(missing)}): {', '.join(sorted(missing))}")
    if extra:
        details.append(f"Sobran palabras ({len(extra)}): {', '.join(sorted(extra))}")
    if diff_counts:
        details.append("Conteos distintos: " + "; ".join(diff_counts))
    if gt_msg:
        details.append(gt_msg)

    return ok, " | ".join(details) if details else "OK"


def write_text(path: Path, text: str) -> None:
    """Escribe texto asegurando que exista el directorio."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def process_single_file(input_path: Path, results_dir: Path) -> Path:
    """
    Procesa un archivo único (modo CLI):
    - imprime resultados
    - genera WordCountResults.txt en results_dir
    """
    start = time.perf_counter()
    parse = read_case_file(input_path)
    elapsed = time.perf_counter() - start

    result_text = format_wordcount_results(parse.counts, elapsed, parse.invalid_tokens)

    # Requisito: WordCountResults.txt
    out_file = results_dir / "WordCountResults.txt"
    write_text(out_file, result_text)

    print(result_text, end="")
    return out_file


def process_test_case(tc_file: Path, data_dir: Path, results_dir: Path) -> Tuple[bool, str]:
    """
    Ejecuta un caso TC#.txt:
    - Genera results/TC#.out.txt
    - Compara con data/TC#.Results.txt si existe
    """
    start = time.perf_counter()
    parse = read_case_file(tc_file)
    elapsed = time.perf_counter() - start

    out_text = format_wordcount_results(parse.counts, elapsed, parse.invalid_tokens)
    out_path = results_dir / f"{tc_file.stem}.out.txt"
    write_text(out_path, out_text)

    expected_path = data_dir / f"{tc_file.stem}.Results.txt"
    if not expected_path.exists():
        return False, f"NO EXPECTED: {expected_path.name} no existe"

    expected_text = expected_path.read_text(encoding="utf-8", errors="replace")
    ok, detail = compare_results(out_text, expected_text)

    return ok, detail


def discover_tc_files(data_dir: Path) -> List[Path]:
    """Encuentra TC*.txt que NO sean *.Results.txt."""
    candidates = sorted(data_dir.glob("TC*.txt"))
    return [p for p in candidates if not p.name.endswith(".Results.txt")]


def write_test_report(
    report_path: Path,
    total: int,
    passed: int,
    case_lines: List[str],
) -> None:
    """Crea results/test_report.txt."""
    failed = total - passed
    lines: List[str] = []
    lines.append("P3 - Test Report")
    lines.append(f"Total: {total}")
    lines.append(f"Passed: {passed}")
    lines.append(f"Failed: {failed}")
    lines.append("")
    lines.extend(case_lines)
    write_text(report_path, "\n".join(lines) + "\n")


def main() -> int:
    """
    Modo 1 (guía): python p3_statistics.py fileWithData.txt
    Modo 2 (evidencia): python p3_statistics.py   -> corre TC*.txt y valida con *.Results.txt
    """
    base_dir = Path(__file__).resolve().parents[1]  # .../P3
    data_dir = base_dir / "data"
    results_dir = base_dir / "results"

    if len(sys.argv) == 2:
        input_path = Path(sys.argv[1]).expanduser().resolve()
        try:
            process_single_file(input_path, results_dir)
            return 0
        except (OSError, ValueError) as exc:
            print(f"ERROR: {exc}")
            return 1

    # Sin parámetros -> correr todos los TC
    tc_files = discover_tc_files(data_dir)
    if not tc_files:
        print(f"ERROR: No se encontraron archivos TC*.txt en {data_dir}")
        return 1

    case_lines: List[str] = []
    passed = 0

    for tc in tc_files:
        try:
            ok, detail = process_test_case(tc, data_dir, results_dir)
            if ok:
                passed += 1
                case_lines.append(f"{tc.stem}: PASS")
                print(f"PASS: {tc.name}")
            else:
                case_lines.append(f"{tc.stem}: FAIL - {detail}")
                print(f"FAIL: {tc.name}")
        except (OSError, ValueError) as exc:
            case_lines.append(f"{tc.stem}: ERROR - {exc}")
            print(f"ERROR: {tc.name} -> {exc}")

    report_path = results_dir / "test_report.txt"
    write_test_report(report_path, total=len(tc_files), passed=passed, case_lines=case_lines)

    return 0 if passed == len(tc_files) else 2


if __name__ == "__main__":
    raise SystemExit(main())
