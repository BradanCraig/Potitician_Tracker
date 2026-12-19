from pathlib import Path

from politician_tracker.scraper.data_collector import TickerScraper
from politician_tracker.scraper.ticker_extractor import TickerExtractor


def main():
    ticker_scraper = TickerScraper(
        url="https://efdsearch.senate.gov",
        check_point=Path("data/trades_checkpoint.csv"),
        start_page=0,
        sleep_interval=7,
        final_path=Path("data/scraped_trades_final.csv"),
        headless=False,
    )
    # ten seconds to click what you need
    input("Click any key when ready to continue")
    ticker_scraper.start_scraping(save_check_points=True)
    ticket_extractor = TickerExtractor(ticker_scraper.final_path)
    ticket_extractor.get_ticker_info()


if __name__ == "__main__":
    main()
