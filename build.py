import base64, html, json, os, subprocess, sys, tempfile

SRC = os.path.dirname(os.path.abspath(__file__))


def img_uri(name):
    # Bilder einbetten, damit sie auch in der iPhone-Vorschau (Dateien-App) erscheinen.
    # Verkleinert auf 480 px Breite (macOS sips), sonst Original.
    path = f"{SRC}/bilder/{name}"
    with tempfile.TemporaryDirectory() as tmp:
        small = f"{tmp}/{name}"
        try:
            subprocess.run(["sips", "--resampleWidth", "480", "-s", "formatOptions", "70", path, "--out", small],
                           check=True, capture_output=True)
            path = small
        except (OSError, subprocess.CalledProcessError):
            pass
        with open(path, "rb") as f:
            return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()


def inline_js(name):
    with open(f"{SRC}/{name}", encoding="utf-8") as f:
        return f"<script>{f.read()}</script>"

OUT = sys.argv[1]
BLOCKS = ["Woche 1–2", "Woche 3–4", "Woche 5–6", "Woche 7–8", "Woche 9 (Deload)"]

ARM = "Arme: 0–2 Wdh. vor Versagen, letzter Satz bis Versagen. Pause 1,5–2 min."
BASE = "Erhalt: Last halten, 1–3 Wdh. vor Versagen. Pause 2–3 min."
CORE = "Bauch: 0–1 Wdh. vor Versagen, saubere Technik vor Last. Pause 60–90 s."
PUSH = "Brust/Schulter: 1–2 Wdh. vor Versagen, Last steigern wie bei den Armen. Pause 2–3 min."
RULES = {"arm": ARM, "base": BASE, "core": CORE, "push": PUSH}


def ex(name, img, sets, reps, target, cues, kind="arm", alt=None):
    if isinstance(sets, int):
        sets = [sets] * 4 + [max(1, round(sets * 0.6))]
    return dict(name=name, img=img, sets=sets, reps=reps, target=target,
                cues=cues, kind=kind, alt=alt)


DAYS = [
    dict(file="montag.html", day="Montag", title="Arme A + Brust/Schulter", dur="ca. 70 min",
         note="Trizeps zuerst, solange du frisch bist.", exs=[
        ex("Kabel-Overhead-Trizepsextension (Seil)", "Cable_Rope_Overhead_Triceps_Extension", [3, 4, 4, 4, 2], "10–15", "Trizeps, vor allem langer Kopf",
           ["Rücken zum Kabelturm, Seil hinter dem Kopf, Schritt nach vorn.",
            "Ellenbogen zeigen nach vorn-oben und bleiben dort.",
            "Unten tief in die Dehnung gehen, oben ganz strecken."]),
        ex("Schrägbankdrücken mit Kurzhanteln", "Incline_Dumbbell_Press", 3, "6–10", "Brust (Erhalt), Trizeps zählt halb",
           ["Bank auf etwa 30° stellen.", "Hanteln kontrolliert bis neben die Brust senken.", "Schulterblätter bleiben hinten unten."], "base"),
        ex("Trizeps-Pushdown (Stange oder Seil)", "Triceps_Pushdown", 3, "10–15", "Trizeps",
           ["Ellenbogen am Körper fixieren.", "Unten ganz strecken, eine Sekunde halten.", "Oberkörper nicht in die Bewegung lehnen."]),
        ex("Seitheben", "Side_Lateral_Raise", 3, "12–20", "Seitliche Schulter (Erhalt)",
           ["Arme leicht gebeugt, bis Schulterhöhe heben.", "Kein Schwung aus dem Rumpf.", "Am Kabel geht es genauso."], "base"),
        ex("Preacher Curl (SZ-Stange oder Maschine)", "Preacher_Curl", 3, "8–12", "Bizeps, Brachialis",
           ["Oberarme liegen voll auf dem Polster.", "Unten ganz strecken, nicht abkürzen.", "Langsam ablassen, etwa 2–3 Sekunden."]),
        ex("Wrist Curls (Handfläche oben)", "Seated_Dumbbell_Palms-Up_Wrist_Curl", [3, 4, 5, 5, 2], "12–20", "Unterarmbeuger, Fingerbeuger",
           ["Unterarme auf Oberschenkeln oder Bank ablegen.", "Unten die Hantel bis in die Finger abrollen lassen.", "Dann Finger schließen und Handgelenk voll beugen."]),
    ]),
    dict(file="dienstag.html", day="Dienstag", title="Beine + Unterarmstrecker", dur="ca. 60 min",
         note="Erhaltungstag für die Beine. Keine Bizeps- oder Trizepsarbeit.", exs=[
        ex("Kniebeuge (alternativ Hackenschmidt oder Beinpresse)", "Barbell_Squat", 3, "6–10", "Quadrizeps, Gesäß (Erhalt)",
           ["Mindestens bis Oberschenkel parallel.", "Knie folgen den Fußspitzen.", "Rumpf fest, Blick geradeaus."], "base"),
        ex("Rumänisches Kreuzheben", "Romanian_Deadlift", 3, "6–10", "Beinbeuger, Gesäß, Rückenstrecker (Erhalt)",
           ["Mit Zughilfen greifen, damit die Unterarmbeuger sich erholen.", "Hüfte nach hinten schieben, Knie leicht gebeugt.", "Stange nah am Bein, Rücken gerade."], "base"),
        ex("Beinbeuger sitzend", "Seated_Leg_Curl", [2, 2, 2, 2, 1], "10–15", "Beinbeuger (Erhalt)",
           ["Polster knapp über der Ferse.", "Voll beugen, langsam zurück."], "base"),
        ex("Wadenheben stehend", "Standing_Calf_Raises", 3, "10–15", "Waden (Erhalt)",
           ["Unten tief dehnen, eine Sekunde halten.", "Oben ganz auf die Zehenspitzen."], "base"),
        ex("Wrist Extensions (Handfläche unten)", "Palms-Down_Dumbbell_Wrist_Curl_Over_A_Bench", [3, 3, 4, 4, 2], "15–20", "Unterarmstrecker",
           ["Unterarme auf der Bank, Hände hängen über die Kante.", "Handrücken so weit wie möglich anheben.", "Langsam ablassen, leichte Hanteln reichen."]),
        ex("Cable Crunch", "Cable_Crunch", 3, "10–15", "Bauch",
           ["Hüfte bleibt stehen, nur der Rumpf rollt ein.", "Unten kurz halten."], "base"),
    ]),
    dict(file="mittwoch.html", day="Mittwoch", title="Arme B + Rücken", dur="ca. 80 min",
         note="Bei Klimmzügen und Rudern ohne Zughilfen greifen, der Griffreiz ist hier erwünscht.", exs=[
        ex("Overhead-Extension sitzend (Kurzhantel oder SZ-Stange)", "Seated_Triceps_Press", 3, "10–15", "Trizeps, vor allem langer Kopf",
           ["Aufrecht sitzen, Gewicht über dem Kopf.", "Hinter dem Kopf tief absenken, Ellenbogen eng.", "Oben ganz strecken."]),
        ex("Klimmzüge im Untergriff oder neutral (alternativ Latzug)", "Chin-Up", 3, "6–10", "Rücken (Erhalt), Bizeps zählt halb",
           ["Unten ganz aushängen.", "Brust zur Stange ziehen.", "Ohne Schwung."], "base"),
        ex("Dips (frei oder Maschine)", "Dips_-_Triceps_Version", 3, "6–10", "Brust (Erhalt), Trizeps",
           ["Bis Oberarme etwa waagerecht absenken.", "Oben ganz strecken.", "Bei Schulterziehen auf die Maschine wechseln."], "base"),
        ex("Rudern am Kabel (alternativ brustgestützt)", "Seated_Cable_Rows", 3, "8–12", "Rücken (Erhalt), Bizeps zählt halb",
           ["Griff zum Bauchnabel ziehen.", "Vorn die Schultern nach vorn gleiten lassen.", "Oberkörper bleibt ruhig."], "base"),
        ex("Trizeps-Pushdown (Seil)", "Triceps_Pushdown_-_Rope_Attachment", [0, 0, 2, 3, 1], "12–20", "Trizeps",
           ["Kommt erst ab Woche 5 dazu.", "Seil unten auseinanderziehen.", "Ellenbogen am Körper."]),
        ex("Incline-Kurzhantel-Curl (alternativ Bayesian Curl am Kabel)", "Incline_Dumbbell_Curl", 3, "10–15", "Bizeps in gedehnter Position",
           ["Bank auf etwa 60°, Arme hängen hinter dem Körper.", "Ellenbogen bleiben hinten.", "Unten ganz strecken."]),
        ex("Reverse Curl (SZ-Stange)", "Reverse_Barbell_Curl", 3, "10–15", "Brachioradialis, Unterarmstrecker",
           ["Obergriff, Handgelenke gerade.", "Ellenbogen am Körper.", "Deutlich leichter als beim normalen Curl."]),
        ex("Wrist Curls (Handfläche oben)", "Seated_Dumbbell_Palms-Up_Wrist_Curl", [3, 4, 4, 4, 2], "12–20", "Unterarmbeuger, Fingerbeuger",
           ["Unterarme ablegen.", "Unten bis in die Finger abrollen lassen.", "Handgelenk voll beugen."]),
    ]),
    dict(file="freitag.html", day="Freitag", title="Arme C + Schulter", dur="ca. 75 min",
         note="Übungen 1+2 und 3+4 gehen als Supersatz: Trizeps, direkt Bizeps, dann Pause. Das spart rund 15 Minuten.", exs=[
        ex("Kabel-Overhead-Trizepsextension (Seil)", "Cable_Rope_Overhead_Triceps_Extension", [3, 4, 4, 4, 2], "10–15", "Trizeps, vor allem langer Kopf",
           ["Wie am Montag.", "Tief in die Dehnung, oben ganz strecken."]),
        ex("Kabel-Curl (alternativ Preacher Curl)", "Standing_Biceps_Cable_Curl", 3, "8–12", "Bizeps, Brachialis",
           ["Ellenbogen am Körper.", "Unten ganz strecken.", "Langsam ablassen."]),
        ex("Trizeps-Pushdown (Seil oder einarmig)", "Triceps_Pushdown_-_Rope_Attachment", [3, 3, 3, 4, 2], "12–20", "Trizeps",
           ["Seil unten auseinanderziehen.", "Ellenbogen am Körper.", "Unten kurz halten."]),
        ex("Hammer Curl", "Hammer_Curls", 3, "10–15", "Brachialis, Brachioradialis",
           ["Daumen zeigen nach oben.", "Kein Schwung aus der Hüfte."]),
        ex("Wrist Curls (Handfläche oben)", "Seated_Dumbbell_Palms-Up_Wrist_Curl", [4, 4, 5, 5, 2], "12–20", "Unterarmbeuger, Fingerbeuger",
           ["Unterarme ablegen.", "Unten bis in die Finger abrollen lassen.", "Handgelenk voll beugen."]),
        ex("Seitheben", "Side_Lateral_Raise", 3, "12–20", "Seitliche Schulter (Erhalt)",
           ["Bis Schulterhöhe heben.", "Kein Schwung."], "base"),
        ex("Reverse Flys an der Maschine (alternativ am Kabel)", "Reverse_Machine_Flyes", [2, 2, 2, 2, 1], "12–20", "Hintere Schulter (Erhalt)",
           ["Arme fast gestreckt nach hinten führen.", "Schultern bleiben unten."], "base"),
    ]),
    dict(file="samstag.html", day="Samstag", title="Beine + Unterarmstrecker", dur="ca. 45 min",
         note="Keine Armübungen hierher verschieben. Samstag und Sonntag sind die zwei Pausentage für Bizeps, Trizeps und Unterarmbeuger.", exs=[
        ex("Beinpresse", "Leg_Press", 3, "8–12", "Quadrizeps, Gesäß (Erhalt)",
           ["Tief absenken, unterer Rücken bleibt am Polster.", "Knie oben nicht durchschlagen."], "base"),
        ex("Beinbeuger liegend (alternativ Hyperextensions)", "Lying_Leg_Curls", 3, "10–15", "Beinbeuger (Erhalt)",
           ["Hüfte bleibt auf dem Polster.", "Voll beugen, langsam zurück."], "base"),
        ex("Wadenheben stehend", "Standing_Calf_Raises", 3, "10–15", "Waden (Erhalt)",
           ["Unten tief dehnen.", "Oben ganz auf die Zehenspitzen."], "base"),
        ex("Wrist Extensions (Handfläche unten)", "Palms-Down_Dumbbell_Wrist_Curl_Over_A_Bench", [3, 3, 4, 4, 2], "15–20", "Unterarmstrecker",
           ["Unterarme auf der Bank.", "Handrücken weit anheben.", "Langsam ablassen."]),
        ex("Hängendes Beinheben", "Hanging_Leg_Raise", 3, "10–15", "Bauch",
           ["Mit Zughilfen oder in Armschlaufen, damit der Griff Pause hat.", "Becken einrollen, nicht nur die Beine heben."], "base"),
    ]),
    # Optionales Add-on, kein fester Wochentag (steht deshalb nicht in der Wochentabelle).
    dict(file="bauch.html", day="Bauch", title="Optionales Bauchtraining", dur="ca. 25 min",
         note="Optional, 1–2× pro Woche mit mindestens 48 h Abstand. Passt gut an Dienstag, Donnerstag oder Samstag. "
              "Machst du sie an Dienstag oder Samstag, lass dort Cable Crunch bzw. Beinheben weg. "
              "Keine Übung belastet den Griff, damit die Unterarme Pause haben.", exs=[
        ex("Cable Crunch (schwer)", "Cable_Crunch", [3, 3, 4, 4, 2], "8–12", "Gerader Bauch, mit Last",
           ["Kniend vor dem Kabelturm, Seil neben dem Kopf.", "Hüfte bleibt stehen, nur der Rumpf rollt Wirbel für Wirbel ein.",
            "Unten 1 Sekunde halten, langsam zurück.", "Last steigern, sobald 12 Wdh. in allen Sätzen klappen."], "core"),
        ex("Knie-/Beinheben am Barrenstuhl", "Knee_Hip_Raise_On_Parallel_Bars", [3, 3, 4, 4, 2], "10–15", "Unterer Bauch, Hüftbeuger",
           ["Unterarme auf den Polstern, Rücken am Polster, kein Hängen am Griff.",
            "Becken einrollen, die Knie Richtung Brust ziehen.",
            "Wird es leicht: Beine gestreckt heben oder Kurzhantel zwischen die Füße."], "core"),
        ex("Ab Roller", "Ab_Roller", [3, 3, 3, 3, 2], "6–12", "Gerader Bauch, Anti-Streckung",
           ["Kniend starten, Bauch fest, Becken leicht eingerollt.",
            "Nur so weit rausrollen, wie das Hohlkreuz ausbleibt.",
            "Gewicht leer lassen. Wird es leicht: weiter rausrollen."], "core"),
        ex("Pallof Press (je Seite)", "Pallof_Press", [3, 3, 3, 3, 2], "10–12", "Schräge Bauchmuskeln, Anti-Rotation",
           ["Seitlich zum Kabel, Griff vor der Brust.", "Arme gerade nach vorn drücken, 2 Sekunden halten.",
            "Rumpf darf sich nicht zum Kabel drehen. Wdh. pro Seite eintragen."], "core"),
        ex("Seitstütz (je Seite)", "Side_Bridge", [2, 2, 3, 3, 1], "30–45 s", "Seitlicher Rumpf",
           ["Ellenbogen unter der Schulter, Körper in einer Linie.", "Hüfte hoch, nicht absinken lassen.",
            "Sekunden ins Wdh.-Feld eintragen. Wird es leicht: Scheibe auf die Hüfte."], "core"),
    ]),
    # Alternative zum Mittwoch: Brust/Schulter statt Rücken. Eigene Seite, damit das Mittwoch-Log sauber bleibt.
    dict(file="mittwoch-push.html", day="Mi Push", title="Arme B + Brust/Schulter", dur="ca. 80 min",
         note="Alternative zum normalen Mittwoch: Brust und Schulter statt Rücken, Armübungen bleiben gleich. "
              "Freitag sind wieder Trizeps und Seitheben dran, deshalb hier keinen Satz zusätzlich bis Versagen bei den Drückübungen. "
              "Fällt der Rücken öfter weg, am Freitag 3 Sätze Rudern ergänzen.", exs=[
        ex("Overhead-Extension sitzend (Kurzhantel oder SZ-Stange)", "Seated_Triceps_Press", 3, "10–15", "Trizeps, vor allem langer Kopf",
           ["Aufrecht sitzen, Gewicht über dem Kopf.", "Hinter dem Kopf tief absenken, Ellenbogen eng.", "Oben ganz strecken."]),
        ex("Flachbankdrücken mit Kurzhanteln", "Dumbbell_Bench_Press", 3, "6–10", "Brust, vordere Schulter, Trizeps zählt halb",
           ["Schulterblätter zusammen und nach unten, leichter Bogen.", "Hanteln tief neben die Brust senken, Ellenbogen ca. 45° vom Körper.",
            "Montag war Schrägbank, heute flach für den mittleren und unteren Brustanteil."], "push"),
        ex("Schulterdrücken sitzend mit Kurzhanteln", "Dumbbell_Shoulder_Press", 3, "8–12", "Vordere und seitliche Schulter, Trizeps zählt halb",
           ["Lehne fast senkrecht, Rücken bleibt an der Lehne.", "Hanteln bis etwa Ohrhöhe absenken.", "Oben nicht ganz zusammenschlagen."], "push"),
        ex("Kabel-Crossover (alternativ Butterfly-Maschine)", "Cable_Crossover", 3, "12–15", "Brust, ohne den Trizeps zu belasten",
           ["Arme leicht gebeugt, Winkel bleibt fix.", "Hinten weit in die Dehnung gehen.", "Vorn die Hände zusammenführen, kurz drücken."], "push"),
        ex("Seitheben (Kabel oder Kurzhantel)", "Side_Lateral_Raise", 3, "12–20", "Seitliche Schulter",
           ["Arme leicht gebeugt, bis Schulterhöhe heben.", "Kein Schwung aus dem Rumpf.", "Langsam ablassen."], "push"),
        ex("Trizeps-Pushdown (Seil)", "Triceps_Pushdown_-_Rope_Attachment", [0, 0, 2, 3, 1], "12–20", "Trizeps",
           ["Kommt erst ab Woche 5 dazu.", "Seil unten auseinanderziehen.", "Ellenbogen am Körper."]),
        ex("Incline-Kurzhantel-Curl (alternativ Bayesian Curl am Kabel)", "Incline_Dumbbell_Curl", [4, 4, 4, 4, 2], "10–15", "Bizeps in gedehnter Position",
           ["Bank auf etwa 60°, Arme hängen hinter dem Körper.", "Ellenbogen bleiben hinten.",
            "4 statt 3 Sätze, weil Klimmzüge und Rudern heute fehlen."]),
        ex("Reverse Curl (SZ-Stange)", "Reverse_Barbell_Curl", 3, "10–15", "Brachioradialis, Unterarmstrecker",
           ["Obergriff, Handgelenke gerade.", "Ellenbogen am Körper.", "Deutlich leichter als beim normalen Curl."]),
        ex("Wrist Curls (Handfläche oben)", "Seated_Dumbbell_Palms-Up_Wrist_Curl", [3, 4, 4, 4, 2], "12–20", "Unterarmbeuger, Fingerbeuger",
           ["Unterarme ablegen.", "Unten bis in die Finger abrollen lassen.", "Handgelenk voll beugen."]),
    ]),
]

CSS = """
:root{--bg:#f4f5f7;--card:#fff;--ink:#16181d;--mute:#5d6470;--line:#dfe2e8;--acc:#b4451f;--accbg:#fbeee8;--base:#2f5f8a;--basebg:#e9f1f8}
@media(prefers-color-scheme:dark){:root{--bg:#121417;--card:#1c1f24;--ink:#eceef1;--mute:#a0a7b3;--line:#2e333b;--acc:#f08a5d;--accbg:#3a2218;--base:#8dbbe3;--basebg:#1b2a38}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}
main{max-width:760px;margin:0 auto;padding:16px}
nav{display:flex;gap:6px;overflow-x:auto;padding:10px 16px;background:var(--card);border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5}
nav a{flex:none;padding:6px 12px;border-radius:999px;text-decoration:none;color:var(--mute);font-weight:600;font-size:14px}
nav a.on{background:var(--acc);color:#fff}
h1{font-size:26px;line-height:1.2;margin:14px 0 4px}
h2{font-size:19px;line-height:1.3;margin:0}
.sub{color:var(--mute);margin:0 0 12px}
.note{background:var(--accbg);border-left:4px solid var(--acc);padding:10px 12px;border-radius:6px;margin:12px 0}
.bar{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:14px 0}
select,button,input[type=date]{font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--ink)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin:14px 0}
.card.base,.card.push{border-left:4px solid var(--base)}
.card.arm,.card.core{border-left:4px solid var(--acc)}
.head{display:flex;gap:10px;align-items:flex-start}
.num{flex:none;width:30px;height:30px;border-radius:50%;background:var(--acc);color:#fff;font-weight:700;display:flex;align-items:center;justify-content:center}
.base .num,.push .num{background:var(--base)}
.dose{font-size:22px;font-weight:700;margin:8px 0 2px}
.target{color:var(--mute);font-size:14px;margin:0 0 10px}
.imgs{display:grid;grid-template-columns:1fr 1fr;gap:8px}
figure{margin:0}
figure img{width:100%;aspect-ratio:3/2;object-fit:cover;border-radius:8px;display:block;background:var(--line)}
figcaption{font-size:12px;color:var(--mute);text-align:center;margin-top:2px}
ul{margin:10px 0 0;padding-left:20px}
.rule{font-size:13px;color:var(--mute);margin:10px 0 0}
.last{font-size:14px;margin:12px 0 0;padding:8px 10px;background:var(--bg);border-radius:8px}
.sets{display:grid;gap:8px;margin-top:10px}
.set{display:flex;align-items:center;gap:8px;border:1px solid var(--line);border-radius:8px;padding:6px 10px;color:var(--mute);font-size:14px}
.set .lbl{flex:none;width:52px;color:var(--ink);font-weight:600}
.set input{width:72px;padding:8px;border-radius:6px;border:1px solid var(--line);background:var(--card);color:var(--ink);font:inherit;font-size:16px;text-align:center}
.set.done{background:var(--accbg);border-color:var(--acc)}
#status{color:var(--mute);font-size:14px}
.del{margin-top:10px;font-size:14px;color:var(--mute)}
.file{display:inline-block;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:var(--card);cursor:pointer}
.file input{display:none}
table{width:100%;border-collapse:collapse;background:var(--card);border-radius:12px;overflow:hidden;border:1px solid var(--line)}
th,td{padding:10px 12px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child td{border-bottom:0}
th{font-size:13px;color:var(--mute)}
td a{color:var(--acc);font-weight:600;text-decoration:none}
.scroll{overflow-x:auto;-webkit-overflow-scrolling:touch}
.nw{white-space:nowrap}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
@media(max-width:480px){main{padding:12px}.card{padding:12px}th,td{padding:8px}h1{font-size:23px}}
footer{color:var(--mute);font-size:13px;margin:24px 0 40px}
footer a{color:inherit}
[hidden]{display:none!important}
"""

e = html.escape


def nav(cur):
    items = [("index.html", "Übersicht")] + [(d["file"], d["day"]) for d in DAYS] + [("verlauf.html", "Verlauf")]
    return "<nav>" + "".join(
        f'<a href="{f}"{" class=on" if f == cur else ""}>{e(t)}</a>' for f, t in items) + "</nav>"


def page(title, cur, body, script=""):
    return f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Arm-Plan"><meta name="theme-color" content="#b4451f">
<title>{e(title)}</title><style>{CSS}</style></head>
<body>{nav(cur)}<main>{body}
<footer>Fotos: <a href="https://github.com/yuhonas/free-exercise-db">free-exercise-db</a> (dort als gemeinfrei ausgewiesen). Hintergründe und Quellen stehen in arm-plan.md.</footer>
</main>{script}</body></html>"""


for d in DAYS:
    cards = []
    for x in d["exs"]:
        assert os.path.exists(f"{SRC}/bilder/{x['img']}_0.jpg"), x["img"]
        cues = "".join(f"<li>{e(c)}</li>" for c in x["cues"])
        cards.append(f"""<section class="card {x['kind']}" data-sets='{json.dumps(x['sets'])}'>
<div class="head"><div class="num"></div><h2>{e(x['name'])}</h2></div>
<p class="dose"><span class="cnt"></span> × {x['reps']}</p>
<p class="target">{e(x['target'])}</p>
<div class="imgs">
<figure><img src="{img_uri(x['img'] + '_0.jpg')}" alt="{e(x['name'])}, Startposition"><figcaption>Start</figcaption></figure>
<figure><img src="{img_uri(x['img'] + '_1.jpg')}" alt="{e(x['name'])}, Endposition"><figcaption>Ende</figcaption></figure>
</div>
<ul>{cues}</ul>
<p class="rule">{e(RULES[x['kind']])}</p>
<p class="last"></p>
<div class="sets"></div>
</section>""")
    opts = "".join(f'<option value="{i}">{e(b)}</option>' for i, b in enumerate(BLOCKS))
    body = f"""<h1>{e(d['day'])}: {e(d['title'])}</h1>
<p class="sub">{e(d['dur'])}</p>
<div class="note">{e(d['note'])}</div>
<div class="bar"><label for="block">Phase:</label><select id="block">{opts}</select>
<label for="date">Datum:</label><input id="date" type="date"></div>
<p id="status"></p>
{''.join(cards)}"""
    slug = d["file"][:-5]
    script = (f"<script>const PAGE={json.dumps(slug)};const BLOCKS={json.dumps(BLOCKS, ensure_ascii=False)};</script>"
              + inline_js("tag.js"))
    open(f"{OUT}/{d['file']}", "w").write(page(f"{d['day']} – Arm-Plan", d["file"], body, script))

week = [("Montag", 0), ("Dienstag", 1), ("Mittwoch", 2), ("Donnerstag", None),
        ("Freitag", 3), ("Samstag", 4), ("Sonntag", None)]
rows = ""
for name, i in week:
    if i is None:
        rows += f"<tr><td>{name}</td><td>frei</td><td></td></tr>"
    else:
        d = DAYS[i]
        rows += f'<tr><td>{name}</td><td><a href="{d["file"]}">{e(d["title"])}</a></td><td class="nw">{e(d["dur"])}</td></tr>'
body = f"""<h1>Arm-Plan: Wochenübersicht</h1>
<p class="sub">8 Wochen Aufbau, 1 Woche Deload. Schwerpunkt Trizeps und Unterarme.</p>
<table><tr><th>Tag</th><th>Einheit</th><th>Dauer</th></tr>{rows}</table>
<div class="card"><h2>Regeln für jede Einheit</h2><ul>
<li><b>Armübungen</b> (orange): 0–2 Wiederholungen vor Versagen, letzter Satz bis Versagen. Pause 1,5–2 Minuten.</li>
<li><b>Erhaltungsübungen</b> (blau): Last halten, 1–3 Wiederholungen vor Versagen. Pause 2–3 Minuten.</li>
<li><b>Progression:</b> Schaffst du in allen Sätzen das obere Ende des Bereichs, Last um die kleinste Stufe erhöhen.</li>
<li><b>Schmerzregel:</b> Schmerz an Ellenbogen oder Handgelenk über 3 von 10 oder bis zum nächsten Tag: Übung tauschen, Sätze um ein Drittel senken.</li>
<li><b>Phase:</b> Auf jeder Tagesseite stellst du die aktuelle Woche ein, die Satzzahlen passen sich an.</li>
<li><b>Logbuch:</b> Trage pro Satz Gewicht und Wiederholungen ein. Die Seite zeigt dir die Werte vom letzten Mal, alle Einheiten stehen unter <a href="verlauf.html">Verlauf</a>.</li>
</ul></div>
<div class="card"><h2>Sätze pro Woche</h2><div class="scroll"><table>
<tr><th>Wochen</th><th>Trizeps</th><th>Bizeps</th><th>Wrist Curls</th><th>Wrist Ext.</th></tr>
<tr><td>1–2</td><td>18</td><td>16,5</td><td>10</td><td>6</td></tr>
<tr><td>3–4</td><td>20</td><td>16,5</td><td>12</td><td>6</td></tr>
<tr><td>5–6</td><td>22</td><td>16,5</td><td>14</td><td>8</td></tr>
<tr><td>7–8</td><td>24</td><td>16,5</td><td>14</td><td>8</td></tr>
<tr><td>9<br>Deload</td><td>13</td><td>11</td><td>6</td><td>4</td></tr>
</table></div><p class="rule">Trizeps und Bizeps fraktional gezählt: Grundübungen zählen halb. Nur steigern, wenn die Lasten steigen und die Ellenbogen ruhig sind.</p></div>
<div class="card core"><h2>Optional: Bauch</h2><p class="sub">Kein fester Tag. 1–2× pro Woche, ca. 25 min, mit mindestens 48 h Abstand.</p>
<p><a href="bauch.html">Zur Bauch-Einheit</a></p></div>
<div class="card push"><h2>Alternative Mittwoch: Brust/Schulter statt Rücken</h2><p class="sub">Gleiche Armübungen, ca. 80 min.</p>
<p><a href="mittwoch-push.html">Zur Mi-Push-Einheit</a></p></div>
<div class="card"><h2>Täglich</h2><ul>
<li>ca. 2.850 kcal, ca. 145 g Protein, 3–5 g Kreatin</li>
<li>Ziel 0,2–0,3 kg Zunahme pro Woche (Wochenmittel der Waage)</li>
<li>mindestens 7 Stunden Schlaf</li>
</ul></div>"""
open(f"{OUT}/index.html", "w").write(page("Arm-Plan", "index.html", body))

names = {d["file"][:-5]: dict(title=f"{d['day']}: {d['title']}", exs=[x["name"] for x in d["exs"]]) for d in DAYS}
body = """<h1>Verlauf</h1>
<p class="sub">Alle eingetragenen Einheiten, neueste zuerst.</p>
<div class="note">Die Einträge liegen nur in diesem Browser auf diesem Gerät. Sichere sie regelmäßig als Datei, denn beim Löschen der Browserdaten gehen sie verloren.</div>
<div class="bar"><button id="json" type="button">Sicherung speichern</button>
<label class="file">Sicherung laden<input id="import" type="file" accept="application/json,.json"></label>
<button id="csv" type="button">Als CSV für Excel</button></div>
<p id="empty" class="sub">Noch keine Einträge. Trage auf einer Tagesseite Gewicht und Wiederholungen ein.</p>
<div id="list"></div>"""
script = f"<script>const NAMES={json.dumps(names, ensure_ascii=False)};</script>" + inline_js("verlauf.js")
open(f"{OUT}/verlauf.html", "w").write(page("Verlauf – Arm-Plan", "verlauf.html", body, script))

print("ok", [d["file"] for d in DAYS])
