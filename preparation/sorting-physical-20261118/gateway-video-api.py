"""Arms API listener; the existing website and vehicle services stay running."""
import os
from rental.service import Broker, RentalServer
from rental.live_video import LiveVideo


def main():
    broker=Broker('/var/lib/armfarm-rental/state.sqlite3')
    video=LiveVideo.from_environment(broker)
    server=RentalServer(('127.0.0.1',8198),broker,os.environ['RENTAL_ORIGIN'],
                        public_entry=os.environ.get('RENTAL_PUBLIC_ENTRY')=='1',live_video=video)
    if video:video.start()
    try:server.serve_forever()
    finally:
        if video:video.close()


if __name__=='__main__':main()
