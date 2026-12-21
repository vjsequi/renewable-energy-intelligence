"""Normalize an already acquired registered station fixture without fetching data."""
from datetime import timedelta
from decimal import Decimal
from typing import NamedTuple
from datetime import datetime
from services.config.sites import STATIONS
from services.calendar import utc

class Observation(NamedTuple):
    station:str
    at:datetime
    value:Decimal
    quality:str

    def current(self,now):
        return self.quality=="original-valid" and timedelta(0)<=utc(now)-self.at<=timedelta(minutes=15)

def observation(station,at,value,unit,quality):
    if station not in STATIONS or unit!="W/m2" or quality not in ("original-valid","invalid","derived"):
        raise ValueError("unverified station metadata")
    radiation=Decimal(str(value))
    if not radiation.is_finite() or radiation<0: raise ValueError("invalid radiation")
    return Observation(station,utc(at),radiation,quality)

def flagged(a,b,*,daylight,threshold=500):
    return (daylight and a.station==b.station and b.at-a.at==timedelta(minutes=10)
        and a.quality==b.quality=="original-valid" and abs(a.value-b.value)>=threshold)
