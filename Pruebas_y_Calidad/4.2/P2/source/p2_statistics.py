"""
p2_statistics.py
Cálculo de medidas estadísticas básicas sin uso de librerías externas.

Calcula:
- Media
- Mediana
- Moda
- Varianza poblacional
- Desviación estándar poblacional

Lee casos de prueba desde ./data (TC*.txt) y genera salidas en ./results.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Tuple


def mean(data: List[float]) -> float:
    """Calcula la media."""
    return sum(data) / len(data)


def median(data: List[float]) -> float:
    """Calcula la mediana."""
    sorted_data = sorted(data)
    n = len(sorted_data)
    mid = n // 2

    if n % 2 == 0:
        return (sorted_data[mid - 1] + sorted_data[mid]) / 2.0

    return sorted_data[mid]


def mode(data: List[float]) -> float:
    """Calcula la moda (si hay empate, regresa el valor menor)."""
    frequencies: dict[float, int] = {}
    for value in data:
        frequencies[value] = frequencies.get(value, 0) + 1

    max_freq = max(frequencies.values())
    modes = [k for k, v in frequencies.items() if v == max_freq]
    return min(modes)


def population_variance(data: List[float]) -> float:
    """Calcula la varianza poblacional."""
    avg = mean(data)
    return sum((x - avg) ** 2 for x in data) / len(data)


def population_std_dev(data: List[float]) -> float:
    """Calcula la desviación estándar poblacional."""
    return population_variance(data) ** 0.5


def read_numbers(file_path: Path) -> Tuple[List[float], List[str]]:
    """
    Lee números desde un archivo de texto.

    Acepta números separados por espacios o saltos de línea.
    Devuelve:
      - lista de números válidos
      - lista de tokens inválidos (no convertibles a float)
    """
    content = file_path.read_text(encoding="utf-8").strip()
    if not content:
        raise ValueError(f"El archivo está vacío: {file_path}")

    tokens = content.split()
    numbers: List[float] = []
    invalid_tokens: List[str] = []

    for token in tokens:
        try:
            numbers.append(float(token))
        except ValueError:
            invalid_tokens.append(token)

    if not numbers:
        raise ValueError(f"No se encontraron números válidos en: {file_path}")

    return numbers, invalid_tokens


def format_results(data: List[float]) -> str:
    """Genera el texto de resultados para un caso."""
    avg = mean(data)
    med = median(data)
    mod = mode(data)
    var_p = population_variance(data)
    std_p = population_std_dev(data)

    lines = [
        f"Media: {avg:.6f}",
        f"Mediana: {med:.6f}",
        f"Moda: {mod:.6f}",
        f"Varianza Poblacional: {var_p:.6f}",
        f"Desv. Estándar Poblacional: {std_p:.6f}",
    ]
    return "\n".join(lines) + "\n"


def process_case(case_file: Path, results_dir: Path) -> Path:
    """Procesa un archivo TC y escribe su salida en results/."""
    numbers, invalid_tokens = read_numbers(case_file)

    if invalid_tokens:
        print(
            f"AVISO: Se ignoraron tokens no numéricos en {case_file.name}: "
            f"{', '.join(invalid_tokens)}"
        )

    output_text = format_results(numbers)
    out_file = results_dir / f"{case_file.stem}.out.txt"
    out_file.write_text(output_text, encoding="utf-8")
    return out_file


def main() -> None:
    """Función principal: procesa todos los TC*.txt en data/."""
    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"
    results_dir = base_dir / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    case_files = sorted(data_dir.glob("TC*.txt"))
    if not case_files:
        raise FileNotFoundError(f"No se encontraron casos en: {data_dir}")

    for case_file in case_files:
        out_file = process_case(case_file, results_dir)
        print(f"OK: {case_file.name} -> {out_file.name}")


if __name__ == "__main__":
    main()
