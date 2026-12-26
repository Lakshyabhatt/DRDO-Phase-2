from skyfield.api import EarthSatellite, load, wgs84
from datetime import datetime
from datetime import timedelta
import math


def load_catalog(filename):
    """
    Reads a TLE catalog and returns a list of satellites.

    Returns:
        [
            {
                "name": "...",
                "tle1": "...",
                "tle2": "...",
            },
            ...
        ]
    """

    satellites = []

    with open(filename, "r") as file:
        lines = [line.strip() for line in file if line.strip()]

    i = 0

    while i < len(lines):

        # Case 1 : Name + TLE1 + TLE2
        if (
            i + 2 < len(lines)
            and not lines[i].startswith("1 ")
            and lines[i + 1].startswith("1 ")
            and lines[i + 2].startswith("2 ")
        ):

            satellites.append({
                "name": lines[i],
                "tle1": lines[i + 1],
                "tle2": lines[i + 2]
            })

            i += 3

        # Case 2 : Only TLE1 + TLE2
        elif (
            i + 1 < len(lines)
            and lines[i].startswith("1 ")
            and lines[i + 1].startswith("2 ")
        ):

            norad = lines[i][2:7].strip()

            satellites.append({
                "name": f"NORAD {norad}",
                "tle1": lines[i],
                "tle2": lines[i + 1]
            })

            i += 2

        else:
            i += 1

    return satellites


ts = load.timescale()

def predict_radec(satellite, latitude, longitude, elevation, obs_time):
    """
    Computes predicted RA/Dec for one satellite at one observation time.

    Returns:
        (ra, dec)
    """
    ra, dec, alt, az = predict_radec_altaz(satellite, latitude, longitude, elevation, obs_time)
    return ra, dec


def predict_radec_altaz(satellite, latitude, longitude, elevation, obs_time):
    """
    Computes predicted RA/Dec AND altitude/azimuth for one satellite at one
    observation time, from a single topocentric propagation.

    Returns:
        (ra, dec, altitude, azimuth) — all in degrees
    """

    observer = wgs84.latlon(
        latitude_degrees=latitude,
        longitude_degrees=longitude,
        elevation_m=elevation
    )

    sat = EarthSatellite(
        satellite["tle1"],
        satellite["tle2"],
        satellite["name"],
        ts
    )


    utc_time = obs_time - timedelta(hours=5, minutes=30)

    t = ts.utc(
        utc_time.year,
        utc_time.month,
        utc_time.day,
        utc_time.hour,
        utc_time.minute,
        utc_time.second
    )

    difference = sat - observer
    topocentric = difference.at(t)

    ra, dec, distance = topocentric.radec()
    alt, az, distance2 = topocentric.altaz()

    return ra.degrees, dec.degrees, alt.degrees, az.degrees


def angular_separation(ra1, dec1, ra2, dec2):
    """
    Returns angular separation (degrees)
    between two RA/Dec positions.
    """

    ra1 = math.radians(ra1)
    dec1 = math.radians(dec1)

    ra2 = math.radians(ra2)
    dec2 = math.radians(dec2)

    cos_theta = (
        math.sin(dec1) * math.sin(dec2)
        +
        math.cos(dec1) * math.cos(dec2)
        * math.cos(ra1 - ra2)
    )

    # Prevent floating point errors
    cos_theta = max(-1.0, min(1.0, cos_theta))

    theta = math.acos(cos_theta)

    return math.degrees(theta)

def shortlist_by_frame2(
    catalog,
    latitude,
    longitude,
    elevation,
    frame2_time,
    observed_ra,
    observed_dec,
    window=10
):
    """
    Single pass over the whole catalog at Frame 2 time.

    For each satellite, computes RA/Dec AND altitude/azimuth from the same
    topocentric position (one SGP4 propagation each, not two). Shortlisting
    is by RA/Dec window only — altitude/azimuth is attached as metadata for
    later display, never used to drop a satellite. A real match sitting
    right near the horizon must not be silently excluded before it's even
    scored (this is what caused the earlier 0-candidates / wrong-satellite
    bugs: a hard altitude cutoff dropped the correct match before RMS ever
    saw it).
    """

    observer = wgs84.latlon(
        latitude_degrees=latitude,
        longitude_degrees=longitude,
        elevation_m=elevation
    )

    utc_time = frame2_time - timedelta(hours=5, minutes=30)

    t = ts.utc(
        utc_time.year,
        utc_time.month,
        utc_time.day,
        utc_time.hour,
        utc_time.minute,
        utc_time.second
    )

    candidates = []

    for sat in catalog:

        satellite = EarthSatellite(
            sat["tle1"],
            sat["tle2"],
            sat["name"],
            ts
        )

        difference = satellite - observer
        topocentric = difference.at(t)

        ra, dec, distance = topocentric.radec()
        alt, az, distance2 = topocentric.altaz()

        error = angular_separation(
            observed_ra,
            observed_dec,
            ra.degrees,
            dec.degrees
        )

        if error <= window:

            sat["frame2_prediction"] = (ra.degrees, dec.degrees)
            sat["frame2_error"] = error
            sat["altitude"] = alt.degrees
            sat["azimuth"] = az.degrees

            candidates.append(sat)

    return candidates

def predict_remaining_frames(
    candidates,
    latitude,
    longitude,
    elevation,
    frame1_time,
    frame3_time
):
    """
    Predict Frame 1 and Frame 3 for shortlisted satellites.
    """

    for sat in candidates:

        # Frame 1
        ra1, dec1, alt1, az1 = predict_radec_altaz(
            sat,
            latitude,
            longitude,
            elevation,
            frame1_time
        )

        # Frame 3
        ra3, dec3, alt3, az3 = predict_radec_altaz(
            sat,
            latitude,
            longitude,
            elevation,
            frame3_time
        )

        sat["predicted"] = [
            (ra1, dec1),
            sat["frame2_prediction"],   # Already computed
            (ra3, dec3)
        ]

        sat["altitudes"] = [alt1, sat["altitude"], alt3]
        sat["azimuths"] = [az1, sat["azimuth"], az3]

    return candidates

def calculate_rms(candidates, observed_positions):

    for sat in candidates:

        errors = []

        for i in range(3):

            obs_ra, obs_dec = observed_positions[i]
            pred_ra, pred_dec = sat["predicted"][i]

            error = angular_separation(
                obs_ra,
                obs_dec,
                pred_ra,
                pred_dec
            )

            errors.append(error)

        rms = math.sqrt(
            sum(e * e for e in errors) / 3
        )

        sat["errors"] = errors
        sat["rms"] = rms

    return candidates


def find_best_match(candidates, top_n=10):
    """
    Sort candidates according to RMS.
    """

    candidates.sort(
        key=lambda sat: sat["rms"]
    )

    return candidates[:top_n]


def crossmatch(
    catalog,
    latitude,
    longitude,
    elevation,
    frame1_time,
    frame2_time,
    frame3_time,
    observed_positions,
    window=10,
    top_n=10,
    rms_threshold=None
):

    total_satellites = len(catalog)

    # Frame 2 shortlist (RA/Dec window only — altitude is metadata, not a filter)
    candidates = shortlist_by_frame2(
        catalog,
        latitude,
        longitude,
        elevation,
        frame2_time,
        observed_positions[1][0],
        observed_positions[1][1],
        window
    )

    # Predict remaining frames
    candidates = predict_remaining_frames(
        candidates,
        latitude,
        longitude,
        elevation,
        frame1_time,
        frame3_time
    )

    # RMS
    candidates = calculate_rms(
        candidates,
        observed_positions
    )

    # Ranking
    best = find_best_match(
        candidates,
        top_n
    )

    best_rms = best[0]["rms"] if best else None

    # Reliable = None if no threshold was set (caller didn't ask for a
    # confidence judgement); otherwise True/False against the threshold.
    reliable = None
    if rms_threshold is not None and best_rms is not None:
        reliable = best_rms <= rms_threshold

    return {
        "total": total_satellites,
        "candidates": len(candidates),
        "matches": best,
        "best_rms": best_rms,
        "rms_threshold": rms_threshold,
        "reliable": reliable
    }