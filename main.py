if __name__ == '__main__':
    import os

    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    from config import config
    from ok import OK

    ok = OK(config)
    ok.start()
