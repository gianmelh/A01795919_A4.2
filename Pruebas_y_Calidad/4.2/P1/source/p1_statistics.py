"""
p1_statistics.py
Cálculo de medidas estadísticas básicas sin uso de librerías externas.
"""

from pathlib import Path
from typing import List
import time


def mean(data: List[float]) -> float:
    """Calcula la media."""
    return sum(data) / len(data)


def median(data: List[float]) -> float:
    """Calcula la mediana."""
    sorted_data = sorted(data)
    n = len(sorted_data)
    mid = n // 2

    if n % 2 == 0:
        return (sorted_data[mid - 1] + sorted_data[mid]) / 2

    return sorted_data[mid]


def mode(data: List[float]) -> float:
    """Calcula la moda (si hay empate, devuelve la menor)."""
    frequencies = {}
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


def read_numbers(file_path: Path) -> List[float]:
    """
    Lee números desde un archivo de texto.
    Acepta números separados por espacios o saltos de línea.
    Ignora tokens no numéricos.
    """
    content = file_path.read_text(encoding="utf-8").strip()
    if not content:
        raise ValueError(f"El archivo está vacío: {file_path.name}")

    tokens = content.split()
    numbers: List[float] = []
    invalid_tokens: List[str] = []

    for token in tokens:
        try:
            numbers.append(float(token))
        except ValueError:
            invalid_tokens.append(token)

    if invalid_tokens:
        print(
            f"AVISO: Se ignoraron tokens no numéricos en {file_path.name}: "
            f"{', '.join(invalid_tokens)}"
        )

    if not numbers:
        raise ValueError(
            f"No se encontraron números válidos en: {file_path.name}"
        )

    return numbers


def format_results(data: List[float]) -> str:
    """Genera el texto de resultados."""
    avg = mean(data)
    med = median(data)
    mod = mode(data)
    var_p = population_variance(data)
    std_p = population_std_dev(data)

    return (
        f"Media: {avg}\n"
        f"Mediana: {med}\n"
        f"Moda: {mod}\n"
        f"Varianza Poblacional: {var_p}\n"
        f"Desviación Estándar Poblacional: {std_p}\n"
    )


def process_case(case_file: Path, results_dir: Path) -> Path:
    """Procesa un archivo de caso de prueba."""
    data = read_numbers(case_file)
    output_text = format_results(data)

    out_file = results_dir / f"{case_file.stem}.out.txt"
    out_file.write_text(output_text, encoding="utf-8")

    print(f"OK: {case_file.name}")
    return out_file


def main() -> None:
    """Función principal."""
    start_time = time.perf_counter()

    base_dir = Path(__file__).resolve().parents[2]
    data_dir = base_dir / "data"
    results_dir = base_dir / "results"
    results_dir.mkdir(exist_ok=True)

    for case_file in sorted(data_dir.glob("TC*.txt")):
        process_case(case_file, results_dir)

    elapsed = time.perf_counter() - start_time
    print(f"Tiempo total de ejecución: {elapsed:.6f} s")

    (results_dir / "run_log.txt").write_text(
        f"Tiempo total de ejecución: {elapsed:.6f} s\n",
        encoding="utf-8",
    )

if __name__ == "__main__":
    main()
