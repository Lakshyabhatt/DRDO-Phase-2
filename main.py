import tkinter as tk
from tkinter import ttk
from datetime import datetime
from tkinter.scrolledtext import ScrolledText

from crossmatch import load_catalog, crossmatch

# Load catalog only once
catalog = load_catalog("catalog.tle")

root = tk.Tk()
root.title("Satellite Crossmatching System")
root.geometry("1000x780")
root.minsize(800, 600)
root.resizable(True, True)

title = ttk.Label(
    root,
    text="Satellite Crossmatching System",
    font=("Arial", 20, "bold")
)

title.pack(pady=(10, 6))

observer_frame = ttk.LabelFrame(
    root,
    text="Observer Information",
    padding=10
)

observer_frame.pack(fill="x", padx=20, pady=6)

ttk.Label(
    observer_frame,
    text="Latitude"
).grid(row=0, column=0, padx=10, pady=8)

lat_entry = ttk.Entry(observer_frame, width=20)
lat_entry.grid(row=0, column=1)

ttk.Label(
    observer_frame,
    text="Longitude"
).grid(row=0, column=2, padx=10)

lon_entry = ttk.Entry(observer_frame, width=20)
lon_entry.grid(row=0, column=3)

ttk.Label(
    observer_frame,
    text="Elevation (m)"
).grid(row=0, column=4, padx=10)

elev_entry = ttk.Entry(observer_frame, width=20)
elev_entry.grid(row=0, column=5)

date_frame = ttk.LabelFrame(
    root,
    text="Observation Date",
    padding=10
)

date_frame.pack(fill="x", padx=20, pady=6)

ttk.Label(
    date_frame,
    text="Date (YYYY-MM-DD)"
).grid(row=0, column=0, padx=10)

date_entry = ttk.Entry(date_frame, width=20)
date_entry.grid(row=0, column=1)

ttk.Label(
    date_frame,
    text="RMS Confidence Threshold (°)"
).grid(row=0, column=2, padx=(30, 10))

rms_threshold_entry = ttk.Entry(date_frame, width=10)
rms_threshold_entry.insert(0, "1.0")
rms_threshold_entry.grid(row=0, column=3)

frames_frame = ttk.LabelFrame(
    root,
    text="Observation Frames",
    padding=10
)

frames_frame.pack(fill="x", padx=20, pady=6)

ttk.Label(frames_frame, text="").grid(row=0, column=0)
ttk.Label(frames_frame, text="Time").grid(row=0, column=1, padx=10)
ttk.Label(frames_frame, text="RA").grid(row=0, column=2, padx=10)
ttk.Label(frames_frame, text="Dec").grid(row=0, column=3, padx=10)

frames = []

for i in range(3):

    ttk.Label(
        frames_frame,
        text=f"Frame {i+1}"
    ).grid(row=i + 1, column=0, padx=(0, 10), pady=4, sticky="w")

    time_entry = ttk.Entry(frames_frame, width=18)
    time_entry.grid(row=i + 1, column=1, padx=10)

    ra_entry = ttk.Entry(frames_frame, width=18)
    ra_entry.grid(row=i + 1, column=2, padx=10)

    dec_entry = ttk.Entry(frames_frame, width=18)
    dec_entry.grid(row=i + 1, column=3, padx=10)

    frames.append(
        {
            "time": time_entry,
            "ra": ra_entry,
            "dec": dec_entry
        }
    )

def run_crossmatch():

    try:

        # Observer Information
        latitude = float(lat_entry.get())
        longitude = float(lon_entry.get())
        elevation = float(elev_entry.get())

        # Date
        date = date_entry.get()

        # Observation Times
        frame1 = datetime.strptime(
            date + " " + frames[0]["time"].get(),
            "%Y-%m-%d %H:%M:%S"
        )

        frame2 = datetime.strptime(
            date + " " + frames[1]["time"].get(),
            "%Y-%m-%d %H:%M:%S"
        )

        frame3 = datetime.strptime(
            date + " " + frames[2]["time"].get(),
            "%Y-%m-%d %H:%M:%S"
        )

        # Observed RA/Dec
        observed_positions = [

            (
                float(frames[0]["ra"].get()),
                float(frames[0]["dec"].get())
            ),

            (
                float(frames[1]["ra"].get()),
                float(frames[1]["dec"].get())
            ),

            (
                float(frames[2]["ra"].get()),
                float(frames[2]["dec"].get())
            )
        ]

        # RMS confidence threshold (optional — blank disables the check)
        threshold_raw = rms_threshold_entry.get().strip()
        rms_threshold = float(threshold_raw) if threshold_raw else None

        # Run Crossmatch
        result = crossmatch(
            catalog,
            latitude,
            longitude,
            elevation,
            frame1,
            frame2,
            frame3,
            observed_positions,
            rms_threshold=rms_threshold
        )

        # Clear previous output
        result_text.delete("1.0", tk.END)

        # Display Statistics
        result_text.insert(
            tk.END,
            f"Total Satellites : {result['total']}\n"
        )

        result_text.insert(
            tk.END,
            f"Candidate Satellites (within RA/Dec window) : {result['candidates']}\n"
        )

        if result["reliable"] is True:
            result_text.insert(
                tk.END,
                f"Best RMS : {result['best_rms']:.6f}°  "
                f"✅ Within threshold ({result['rms_threshold']}°) — likely a real match\n\n",
                "good"
            )
        elif result["reliable"] is False:
            result_text.insert(
                tk.END,
                f"Best RMS : {result['best_rms']:.6f}°  "
                f"⚠ Exceeds threshold ({result['rms_threshold']}°) — this may NOT be a real match; "
                f"check inputs or catalog coverage\n\n",
                "warn"
            )
        elif result["best_rms"] is not None:
            result_text.insert(
                tk.END,
                f"Best RMS : {result['best_rms']:.6f}°\n\n"
            )
        else:
            result_text.insert(tk.END, "\n")

        result_text.insert(
            tk.END,
            "Top Matches\n",
            "header"
        )

        result_text.insert(
            tk.END,
            "-" * 50 + "\n"
        )

        for i, sat in enumerate(result["matches"], 1):

            result_text.insert(
                tk.END,
                f"Rank {i} — {sat['name']}\n",
                "header"
            )

            result_text.insert(
                tk.END,
                f"RMS : {sat['rms']:.6f}\n"
            )

            def flag_for(alt):
                if alt < 0:
                    return " ⚠ BELOW HORIZON"
                elif alt < 10:
                    return " (near horizon)"
                return ""

            alt2 = sat["altitude"]

            result_text.insert(
                tk.END,
                f"Altitude : {alt2:.2f}°{flag_for(alt2)}\n"
            )

            if alt2 < 0:
                result_text.insert(
                    tk.END,
                    "⚠ Not physically observable — check your inputs.\n\n",
                    "warn"
                )
            elif alt2 < 10:
                result_text.insert(
                    tk.END,
                    "Near horizon — low confidence, atmospheric effects likely.\n\n",
                    "caution"
                )
            else:
                result_text.insert(tk.END, "\n")

    except Exception as e:

        result_text.delete("1.0", tk.END)
        result_text.insert(tk.END, str(e))
        

crossmatch_button = ttk.Button(
    root,
    text="Crossmatch",
    command=run_crossmatch
)

crossmatch_button.pack(pady=6)


result_frame = ttk.LabelFrame(
    root,
    text="Results",
    padding=10
)

result_frame.pack(fill="both", expand=True, padx=20, pady=(6, 15))

result_text = ScrolledText(
    result_frame,
    width=90,
    height=24,
    font=("Consolas", 10)
)

result_text.pack(fill="both", expand=True)

result_text.tag_configure("header", font=("Consolas", 10, "bold"))
result_text.tag_configure("good", foreground="#1a7f37")
result_text.tag_configure("warn", foreground="#c0392b", font=("Consolas", 10, "bold"))
result_text.tag_configure("caution", foreground="#b8860b")

root.mainloop()