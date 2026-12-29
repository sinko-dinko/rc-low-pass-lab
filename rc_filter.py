#!/usr/bin/env python3
"""Analytical model of a first-order RC low-pass filter."""
import argparse
import csv
import math
from pathlib import Path

def cutoff(resistance, capacitance):
    """Return the cutoff frequency in Hz for R in ohms and C in farads."""
    return 1 / (2 * math.pi * resistance * capacitance)

def frequency_response(frequency, fc):
    """Return magnitude in dB and phase shift in degrees."""
    x = frequency / fc
    return -20 * math.log10(math.hypot(1, x)), -math.degrees(math.atan(x))

def step_response(time, tau):
    """Return Vout/Vin after a unit step applied to an uncharged capacitor."""
    return -math.expm1(-time / tau)

def bode_points(fc, count=121):
    """Sample from two decades below to two decades above the cutoff."""
    return [(f, *frequency_response(f, fc)) for f in
            (fc * 10 ** (-2 + 4 * i / (count - 1)) for i in range(count))]

def write_csv(path, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['frequency_hz', 'magnitude_db', 'phase_deg'])
        writer.writerows(tuple(f'{v:.8g}' for v in row) for row in rows)

def write_plot(path, rows, fc, tau):
    x0, x1, xa = 93, 825, 459
    def x(f):
        return xa + math.log10(f/fc) * (x1-x0) / 4
    def ay(db):
        return 157 - db * 4.65
    def py(deg):
        return 414 - deg * 1.65
    def poly(column, y, color):
        p = ' '.join(f'{x(row[0]):.1f},{y(row[column]):.1f}' for row in rows)
        return f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="3"/>'
    def label(x, y, value, **attrs):
        style = ' '.join(f'{k.replace("_","-")}="{v}"' for k,v in attrs.items())
        return f'<text x="{x}" y="{y}" {style}>{value}</text>'
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="650" viewBox="0 0 900 650" role="img">',
        '<title>Bode-Diagramm eines idealen RC-Tiefpasses</title>',
        '<desc>Amplitudengang und Phase fallen mit steigender Frequenz.</desc>',
        '<rect width="900" height="650" fill="#eaf3f9" rx="18"/>',
        '<g font-family="system-ui,sans-serif" fill="#142b42" font-size="15">',
        label(50, 41, 'MODELLRECHNUNG / ANALOGTECHNIK', fill='#086451', font_weight='700'),
        label(50, 80, 'RC-Tiefpass: Bode-Diagramm', font_size='32', font_weight='700'),
        label(50, 111, f'Grenzfrequenz {fc:.5g} Hz  ·  Zeitkonstante {tau*1000:.5g} ms'),
        '<rect x="93" y="146" width="732" height="211" fill="#ffffff"/>',
        '<rect x="93" y="403" width="732" height="171" fill="#ffffff"/>',
        label(x0, 139, 'Verstärkung (dB)', font_weight='700'),
        label(x0, 396, 'Phase (°)', font_weight='700'),
    ]
    for decade in range(-2, 3):
        at = x(fc * 10**decade)
        color = '#11785f' if decade == 0 else '#cad9e5'
        for a,b in [(146,357),(403,574)]:
            svg.append(f'<path d="M {at},{a} V {b}" fill="none" stroke="{color}" stroke-dasharray="4 4"/>')
        svg.append(label(at, 596, f'{fc*10**decade:.4g}', text_anchor='middle'))
    for ticks,y in [([0,-10,-20,-30,-40],ay),([0,-30,-60,-90],py)]:
        for tick in ticks:
            at = y(tick)
            svg.append(f'<path d="M {x0},{at} H {x1}" fill="none" stroke="#cad9e5"/>')
            svg.append(label(x0-10, at+5, tick, text_anchor='end'))
    svg += [poly(1, ay, '#11785f'), poly(2, py, '#174f9d'),
            f'<circle cx="{xa}" cy="{ay(-10*math.log10(2))}" r="5" fill="#11785f"/>',
            f'<circle cx="{xa}" cy="{py(-45)}" r="5" fill="#174f9d"/>',
            label(xa+12, ay(-10*math.log10(2))-8, '−3,01 dB', font_weight='700'),
            label(xa+12, py(-45)-10, '−45°', font_weight='700'),
            label(459, 624, 'Frequenz (Hz, logarithmisch)',text_anchor='middle'),
            '</g></svg>']
    path.write_text('\n'.join(svg)+'\n', encoding='utf-8')

def positive(text):
    try:
        value = float(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError('eine Zahl ist erforderlich') from exc
    if not math.isfinite(value) or value <= 0:
        raise argparse.ArgumentTypeError('Wert muss positiv und endlich sein')
    return value

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--r-ohm', type=positive, default=1000.)
    parser.add_argument('--c-uf', type=positive, default=0.1)
    parser.add_argument('--out', type=Path, default=Path('output'))
    args = parser.parse_args()
    tau = args.r_ohm * (args.c_uf * 1e-6)
    if not (1e-15 <= tau <= 1e15):
        parser.error('RC muss zwischen 1e-15 und 1e15 Sekunden liegen')
    fc = cutoff(args.r_ohm, args.c_uf * 1e-6)
    args.out.mkdir(parents=True, exist_ok=True)
    rows = bode_points(fc)
    write_csv(args.out / 'bode.csv', rows)
    write_plot(args.out / 'bode.svg', rows, fc, tau)
    db, phase = frequency_response(fc, fc)
    print(f'RC = {tau:.6g} s; f_c = {fc:.6g} Hz')
    print(f'Bei f_c: {db:.3f} dB und {phase:.1f}°')
    print(f'Nach einer Zeitkonstante: {step_response(tau, tau):.2%} der Eingangsspannung')
    print(f'CSV und Diagramm: {args.out}')

if __name__ == '__main__':
    main()
