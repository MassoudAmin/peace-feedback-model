"""Download the public data that these scripts read, from the sources and at the versions used for the book, and check each file.

    python get_data.py                 everything (about 110 MB; one of the files unpacks to 127 MB)
    python get_data.py war             only one group: war, reservoirs, household, frequency

Nothing is redistributed here. Each source has its own terms; CREDITS.md lists them."""
import hashlib, io, os, sys, time, urllib.request, zipfile
os.chdir(os.path.dirname(os.path.abspath(__file__)))
RAW = 'https://raw.githubusercontent.com/'
PEACE = RAW + 'svmiller/peacesciencer/fe150a2648056fbd4fbbbd833f0c9e437b2ed04b/data/'
LEVELS = RAW + 'esmyers/LakePowellLevels/5679557cbc4d22680eb037f36f846f8cf063fafc/'
RIVER = RAW + 'steps-re/colorado-river/63263e1426f45bda0015c7ba440691fac7cec908/outputs/'
REGIONS = RAW + 'jsteyaert/ResOpsUS_Analysis/bcc3151f5dcd4426e39f8c620e7f85109e5ae46a/data/HUC_FF/monthly_FF/'
GRID = RAW + 'philbox2/Power-Grid-Frequency-Data/7a317c50d5dddcf9caceedaf90b355e7824e2eca/Germany/'
HOUSE = ['https://archive.ics.uci.edu/static/public/235/individual+household+electric+power+consumption.zip',      # the source
         RAW + 'jbrownlee/Datasets/master/household_power_consumption.zip']                                          # a copy, used when the source does not answer
FILES = {
    'war': {
        'war/cow_war_inter.rda': (PEACE + 'cow_war_inter.rda', 'd727523be3ab6f35653adc62a9b893101c8342e152af084d96f1297bb9a56131'),
        'war/cow_contdir.rda': (PEACE + 'cow_contdir.rda', '779062fb96238a7c55dbb3436a0925f67d8f0b5bd8e522731c0c3c55f492dd70'),
        'war/cow_mindist.rda': (PEACE + 'cow_mindist.rda', '9fa13d911c454d463044bf13a711c64b90a6131246e2d239dcdf4d01f2f263b4'),
        'war/cow_majors.rda': (PEACE + 'cow_majors.rda', '673cb752c2d1af045ea8e2c602b45bc037b84dda9537bfb060142ff255c7f2b6'),
        'war/cow_nmc.rda': (PEACE + 'cow_nmc.rda', 'c265ab4ffa73c87ddc565ce08a12963e8a6aa5020a56e3658108add14b24e82d'),
        'war/cow_states.rda': (PEACE + 'cow_states.rda', '9248b9fc801124d2bb48c58740bb335a1ee4938c4096e4d5e0bd01c22bf1dc09'),
        'war/cow_ddy.rda': (PEACE + 'cow_ddy.rda', '63a8c76209ac0a8223df840b22b01fb089d54475236297abbddfd3c8c648b695'),
        'war/cow_mid_ddydisps.rda': (PEACE + 'cow_mid_ddydisps.rda', '2db5aeef570a727cd4b28d7f56ad49193d79bbb018019e9225d53321a11d5e45'),
        'war/atop_alliance.rda': (PEACE + 'atop_alliance.rda', '1449ca0369aed33ccf3ac66e959d1d7429c981a3840981facc84fcb2c2bc0441'),
        'war/ucdp_acd.rda': (PEACE + 'ucdp_acd.rda', 'e040581fa00a27a21544c5cc8d012fb841d64f2bb99d1a483c6ae68c465e6bdc'),
    },
    'reservoirs': {
        'reservoirs/Elevation_TimeSeries.csv': (LEVELS + 'Elevation_TimeSeries.csv', '29094b9448a974dd939b6c3e1996eb959e8647057465b8e45778af57d1126235'),
        'reservoirs/basin_daily.json': (RIVER + 'basin_daily.json', 'ba8febe692c3c6110e9bef32660dcc52e9ca6db2a093ef8c97bd4f27363d8dbc'),
        'reservoirs/HUC3monthly_averages.csv': (REGIONS + 'HUC3monthly_averages.csv', '9ad1144df792fcd44be7b3dfa59c1c6d7bf4161606c1cba3bc7bac88a055067e'),
        'reservoirs/HUC5monthly_averages.csv': (REGIONS + 'HUC5monthly_averages.csv', '0a94ba532507676bb5c7ad0ac4786c490b78ea4a09639ef2508cd524002c37aa'),
        'reservoirs/HUC6monthly_averages.csv': (REGIONS + 'HUC6monthly_averages.csv', '5d19b999051773ca21a217727dbefce5ab8631b7aef9ac6d5d50228b7a5ea48c'),
        'reservoirs/HUC7monthly_averages.csv': (REGIONS + 'HUC7monthly_averages.csv', 'a03f5ef800889beda40681270e574a505118277071e8a6617d8831a1e1afab07'),
        'reservoirs/HUC8monthly_averages.csv': (REGIONS + 'HUC8monthly_averages.csv', '339d281003963fe41a7a8043e316d5335e76095c085908031669ae4523b3a202'),
        'reservoirs/HUC9monthly_averages.csv': (REGIONS + 'HUC9monthly_averages.csv', 'e731f5fad93b69470fc29de07975ee5d8132ebdbdcafe3ed0b5d21e8f4356525'),
        'reservoirs/HUC10monthly_averages.csv': (REGIONS + 'HUC10monthly_averages.csv', '04e9af8cca18848ac830c5d0051490e8762b972a0ecf43ca655d5d9d9ac00dd8'),
        'reservoirs/HUC11monthly_averages.csv': (REGIONS + 'HUC11monthly_averages.csv', 'c91db272bba3689cc16498689d41926f686e3dd4aee467ce46b62d9fe5eb5493'),
        'reservoirs/HUC12monthly_averages.csv': (REGIONS + 'HUC12monthly_averages.csv', 'd1450fa6ecd55643739519b4fa7acf43922655d2170c6cc14506aa4c226d3315'),
        'reservoirs/HUC14monthly_averages.csv': (REGIONS + 'HUC14monthly_averages.csv', 'bbada1d98fb2030ccb63d2e151b0a6026f440191c0aa9daa8530aaaeba7e1bd0'),
        'reservoirs/HUC15monthly_averages.csv': (REGIONS + 'HUC15monthly_averages.csv', '50df060abfb4e54f28631532203f006d4cbb70211f3c5e8fded24119cc6a9137'),
        'reservoirs/HUC16monthly_averages.csv': (REGIONS + 'HUC16monthly_averages.csv', 'c0343e23d1d5dfcbc296db0aae198cf4ee27acfb1ef023e49abb434f4bb63275'),
        'reservoirs/HUC17monthly_averages.csv': (REGIONS + 'HUC17monthly_averages.csv', 'da08298713c06426185706d0b0b31261fa57f8b6ba9293c3c6e58a09e20736cc'),
        'reservoirs/HUC18monthly_averages.csv': (REGIONS + 'HUC18monthly_averages.csv', 'a0140c9f9330310466896754a2d8bad2eab3895d058dd91df24074fa0162da5e'),
    },
    'household': {
        'household_power_consumption.txt': (HOUSE, '4259c9d7ece5dbee9ab8d53682baac68d791c864f0f64a52b4043cb3b90894b7'),
    },
    'frequency': {
        'frequency/2017.zip': (GRID + '2017.zip', '05257a29345d4a6242f21488f2359d761dd3f16d48e5c06e1a42adfeec4ea570'),
        'frequency/2018.zip': (GRID + '2018.zip', 'ee7f69a19d6331dbb79b50c471c5597d338851a31c5bce12f59ab58aa68c7e61'),
        'frequency/2019.zip': (GRID + '2019.zip', 'c7a567f6daf6b6fdde21f0c7a67df72b9745b981b75ae08aa647bdf70afccd2d'),
    },
}

def fetch(url):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'python'}), timeout=120) as r: return r.read()
        except Exception as e:
            err = e; time.sleep(2 * (k + 1))
    raise err

def main(groups):
    bad = 0
    for g in groups:
        for path, (urls, sha) in FILES[g].items():
            path = 'data/' + path; os.makedirs(os.path.dirname(path), exist_ok=True)
            if os.path.exists(path) and hashlib.sha256(open(path, 'rb').read()).hexdigest() == sha: print('have     ', path); continue
            ok = False
            for u in (urls if isinstance(urls, list) else [urls]):
                try: b = fetch(u)
                except Exception as e: print('no answer', u.split('/')[2], '|', e); continue
                if path.endswith('.txt') and u.endswith('.zip'):
                    z = zipfile.ZipFile(io.BytesIO(b)); b = z.read(next(n for n in z.namelist() if n.endswith('.txt')))
                if hashlib.sha256(b).hexdigest() == sha: open(path, 'wb').write(b); print('downloaded', path, f'{len(b)/1e6:.1f} MB'); ok = True; break
                print('different from the version used for the book:', u)
            bad += not ok
    print('all files are in place' if not bad else f'{bad} file(s) missing'); return bad

if __name__ == '__main__':
    want = sys.argv[1:] or list(FILES)
    unknown = [g for g in want if g not in FILES]
    if unknown: sys.exit('groups are: ' + ', '.join(FILES))
    sys.exit(1 if main(want) else 0)
