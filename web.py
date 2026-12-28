"""Where the data comes from, and a patient downloader."""
import datetime as dt, time, urllib.error, urllib.request

SDO, NOAA = 'https://sdo.gsfc.nasa.gov/assets/img', 'https://services.swpc.noaa.gov/json/goes/primary'
UTC = dt.timezone.utc


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (profile picture builder)'})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=40) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == 4: raise      # 404 means "not published yet"; the caller decides
            why = e
        except OSError as e:                            # timeouts and dropped connections
            if attempt == 4: raise
            why = e
        print('retrying', url.rsplit('/', 1)[-1], why, flush=True); time.sleep(15 * (attempt + 1))
