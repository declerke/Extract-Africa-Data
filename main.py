import sys
import logging
import concurrent.futures
import click

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

SECTOR_MAP = {
    "energy":         "extractors.energy_data",
    "aquastat":       "extractors.aquastat",
    "nature":         "extractors.nature_faostat",
    "adaptation":     "extractors.wdi_adaptation",
    "cfcm":           "extractors.cfcm_oecd",
    "mining":         "extractors.mining",
    "infrastructure": "extractors.infra_data",
}


def _run_sector(sector_key: str) -> dict:
    import importlib
    module_path = SECTOR_MAP[sector_key]
    logger.info("Starting sector: %s", sector_key)
    try:
        module = importlib.import_module(module_path)
        result = module.run()
        logger.info(
            "Completed [%s]: accepted=%d dropped=%d loaded=%d",
            sector_key, result["accepted"], result["dropped"], result["loaded"],
        )
        return result
    except Exception as exc:
        logger.error("Sector [%s] failed: %s", sector_key, exc)
        return {"sector": sector_key, "error": str(exc)}


@click.group()
def cli():
    pass


@cli.command("run-sector")
@click.option("--sector", required=True, type=click.Choice(list(SECTOR_MAP.keys())), help="Sector to run")
def run_sector(sector):
    """Run a single sector extractor."""
    result = _run_sector(sector)
    _print_summary([result])


@cli.command("run-all")
@click.option("--workers", default=4, show_default=True, help="Number of parallel workers")
def run_all(workers):
    """Run all sector extractors in parallel."""
    sectors = list(SECTOR_MAP.keys())
    results = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(_run_sector, s): s for s in sectors}
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())

    _print_summary(results)


def _print_summary(results: list[dict]) -> None:
    click.echo("\n" + "=" * 60)
    click.echo("PIPELINE SUMMARY")
    click.echo("=" * 60)
    total_accepted = total_dropped = total_loaded = 0
    for r in results:
        if "error" in r:
            click.echo(f"  {r['sector']:<16} ERROR: {r['error']}")
        else:
            click.echo(
                f"  {r['sector']:<16} accepted={r['accepted']:>5}  "
                f"dropped={r['dropped']:>4}  loaded={r['loaded']:>5}"
            )
            total_accepted += r["accepted"]
            total_dropped  += r["dropped"]
            total_loaded   += r["loaded"]
    click.echo("-" * 60)
    click.echo(f"  {'TOTAL':<16} accepted={total_accepted:>5}  dropped={total_dropped:>4}  loaded={total_loaded:>5}")
    click.echo("=" * 60 + "\n")


if __name__ == "__main__":
    cli()
