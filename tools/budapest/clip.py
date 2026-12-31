"""clip_by_rect that does not give up: shapely's quick way trips over a ring that only touches the edge of the box"""
import shapely


def rect(g, *box):
    try: return shapely.clip_by_rect(g, *box)
    except shapely.errors.GEOSException: return shapely.make_valid(g).intersection(shapely.box(*box))
