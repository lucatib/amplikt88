#!/usr/bin/env python3
"""Switch-on transient: heater-to-cathode voltage of the long-tailed pair (V2).

    python3 spice/warmup_study.py            -> results/warmup/warmup.json + warmup.png

At steady state the LTP cathodes sit at about 91 V and the heaters near ground
(artificial centre tap R24/R25 to GND), within the ECC83's 180 V heater-to-cathode
limit. At switch-on the valves are cold: V1 draws no current, so its anode and
with it the LTP grid rise towards the unloaded B_V1. If the LTP warms up before
V1 has pulled its anode down, the pair acts as a cathode follower and its
cathodes follow the grid. This bench checks how high they go.

Model:
  * Amplifier: the schematic netlist (results/v1-parallel/schematic-export.cir) with
    the current C7/C8 0.47u and C16 1u, bias trimmers where they give 60 mA.
  * HV supply as in psu_study.py (500 mA winding: 346 V rms no load, 33 ohm, 20 mH,
    bridge, C1 100u, L1 5 H / 80 ohm, C2 100u, bleeder R30 100k), switched on at t=0
    from discharged capacitors. Bias supply as in bias_bridge_study.py (bridge, 28.3
    ohm, C13, R23, C14, R34, C19).
  * Warm-up: each valve's cathode current (anode, screen and grid) is multiplied by
    an emission factor that goes from 0 to 1 along a smooth curve. ECC83 from about
    6 s to 20 s, KT88 from about 12 s to 35 s. A cold cathode conducts nothing, also
    not as a grid-cathode diode. 100 Mohm of heater-cathode leakage to ground on
    every cathode node keeps the cold nodes defined.
  * Scenarios move one ECC83 earlier or later by a few seconds (valve spread) and
    raise the mains by 10 %; one fault case has V1 without emission.

The warm-up curve is an assumption, not a measurement: valves differ, and so does
the heater winding's regulation when cold heaters draw more current.
"""
import json
import math
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE/'results/warmup'
NETLIST = HERE/'results/v1-parallel/schematic-export.cir'
TRIM_POS = 0.816          # from schematic-verify.json: 60 mA per KT88
VKF_MAX = 180.0           # ECC83, heater to cathode
T_END = float(__import__("os").environ.get("T_END", 80))

# Emission factor vs time (s) for a valve whose heater is "on time"; shifted per scenario.
ECC83_CURVE = [(0, 0), (6, 0), (8, .02), (10, .1), (12, .3), (14, .6), (16, .85), (20, 1)]
KT88_CURVE = [(0, 0), (12, 0), (15, .02), (18, .1), (21, .3), (24, .6), (28, .85), (35, 1)]

MODELS = """
.model DGRID D(IS=1n RS=1 CJO=0.5p TT=1n)
* Koren triode with emission factor V(E) (0 cold .. 1 warm)
.subckt TRIODEW A G K E MU=112.4 EX=1.1 KG1=813 KP=623 KVB=10670 RGI=2k CGK=2.3p CGP=1.7p CPK=0.9p
RG G GI {RGI}
BDG GI K I = V(E)*2e-4*pwr(max(V(GI,K),0),1.5) + 1e-12*V(GI,K)
BE1 E1 0 V = V(A,K)/KP*ln(1+exp(KP*(1/MU+V(GI,K)/sqrt(KVB+V(A,K)*V(A,K)))))
BIP A K I = V(E)*u(V(E1))*2*pwr(abs(V(E1)),EX)/KG1
CGK GI K {CGK}
CGP GI A {CGP}
CPK A K {CPK}
RE1 E1 0 1e9
.ends TRIODEW
.subckt ECC83W A1 G1 K1 A2 G2 K2 E
X1 A1 G1 K1 E TRIODEW MU=112.4 EX=1.1 KG1=813 KP=623 KVB=10670 CGK=1.6p CGP=1.7p CPK=0.46p
X2 A2 G2 K2 E TRIODEW MU=112.4 EX=1.1 KG1=813 KP=623 KVB=10670 CGK=1.6p CGP=1.7p CPK=0.46p
.ends ECC83W
.subckt KT88W A G2 G1 K E
RG G1 GI 1k
BDG GI K I = V(E)*2e-3*pwr(max(V(GI,K),0),1.5) + 1e-12*V(GI,K)
BE1 E1 0 V = max(V(G2,K),1)/39.0*ln(1+exp(39.0*(1/7.63+V(GI,K)/max(V(G2,K),1))))
BIA A K I = V(E)*u(V(E1))*2*pwr(abs(V(E1)),1.592)/2008*tanh(max(V(A,K),0)/49.2)*(1+max(V(A,K),0)/703)
BIG G2 K I = V(E)*u(V(E1))*2*pwr(abs(V(E1)),1.592)/41000
CGK GI K 14p
CGP GI A 0.8p
CPK A K 8p
RE1 E1 0 1e9
.ends KT88W
"""


def library_subckt(name):
    """A subcircuit copied unchanged from amplikt88.lib."""
    lib = (HERE/'amplikt88.lib').read_text()
    return re.search(rf'(?ms)^\.subckt {name} .*?^\.ends {name}\b', lib).group(0)


SCENARIOS_ALL = {
    'nominal': dict(mains=1.0, v1=0, v2=0),
    'mains +10 %': dict(mains=1.1, v1=0, v2=0),
    'LTP 3 s early': dict(mains=1.1, v1=0, v2=-3),
    'V1 3 s late': dict(mains=1.1, v1=3, v2=0),
    'LTP 3 s late': dict(mains=1.1, v1=0, v2=3),
    'V1 dead (fault)': dict(mains=1.1, v1=None, v2=0),
    # remedies, worst spread case
    'fix: HT delay 40 s': dict(mains=1.1, v1=3, v2=0, ht_delay=40),
    'fix: zener 150 V on LTP_K': dict(mains=1.1, v1=3, v2=0, zener=150),
    'fix: zener, V1 dead': dict(mains=1.1, v1=None, v2=0, zener=150),
}
ONLY = __import__('os').environ.get('ONLY')
SCENARIOS = {k: v for k, v in SCENARIOS_ALL.items() if not ONLY or k == ONLY}


def pwl(curve, shift):
    if shift is None:
        return 'PWL(0 0 1 0)'
    pts = [(0, 0)] + [(max(t+shift, 1e-3), e) for t, e in curve[1:]]
    return 'PWL(' + ' '.join(f'{t:g} {e:g}' for t, e in pts) + ')'


def amplifier():
    net = NETLIST.read_text()
    net = re.sub(r'(?m)^\.(title|include|end)\b.*\n?', '', net).replace('/', '')
    for ref, val in (('C7', '0.47u'), ('C8', '0.47u'), ('C16', '1u')):
        net, n = re.subn(rf'(?m)^({ref} \S+ \S+ )\S+', rf'\g<1>{val}', net)
        assert n == 1, ref
    net = re.sub(r'POS=[0-9.]+', f'POS={TRIM_POS}', net)
    net, n = re.subn(r'(?m)^(XV[12] .*) ECC83$', lambda m: m.group(1) + ' EM_' + m.group(1)[1:3] + ' ECC83W', net)
    assert n == 2
    net, n = re.subn(r'(?m)^(XV[34] .*) KT88$', r'\1 EM_KT KT88W', net)
    assert n == 2
    return net


def circuit(s):
    hv = 346*math.sqrt(2)*s['mains']
    bias = 60*math.sqrt(2)*s['mains']
    leak = ''.join(f'RLK{i} {k} GND 100meg\n' for i, k in enumerate(
        ['LTP_K', 'V1_K', 'Net-_V1A-K_', 'V3_K', 'V4_K']))
    if s.get('zener'):   # clamp: anode to ground, cathode on the LTP cathodes
        leak += f"DZ GND LTP_K DZ\n.model DZ D(IS=1n N=1.5 RS=20 BV={s['zener']} IBV=1m)\n"
    return f"""* amplikt88 switch-on
{MODELS}
{library_subckt('POT_TRIM')}
{library_subckt('OT_PP_UL')}
{amplifier()}
* HV supply
VS ha hb SIN(0 {hv:.2f} 50 {s.get('ht_delay', 0)})
RS ha ha1 33
LS ha1 ha2 20m
D1 ha2 hp DB
D2 hb hp DB
D3 GND ha2 DB
D4 GND hb DB
RHB hb GND 10meg
C1 hp GND 100u IC=0
L1 hp hl 5
RL1 hl B_PLUS 80
C2 B_PLUS GND 100u IC=0
R30 B_PLUS GND 100k
* bias supply (bridge, + to ground, - to the raw node)
VSB ba bb SIN(0 {bias:.2f} 50)
RSB ba ba1 28.3
RBB bb GND 1meg
DB1 ba1 GND DR
DB2 bb GND DR
DB3 BIAS_RAW ba1 DR
DB4 BIAS_RAW bb DR
C13 BIAS_RAW GND 100u IC=0
R23 BIAS_RAW VBIAS_NEG 2.7k
C14 VBIAS_NEG GND 100u IC=0
R34 BIAS_RAW BIAS_CCS 2.2k
C19 BIAS_CCS GND 100u IC=0
* emission factors
VEM1 EM_V1 GND {pwl(ECC83_CURVE, s['v1'])}
VEM2 EM_V2 GND {pwl(ECC83_CURVE, s['v2'])}
VEMK EM_KT GND {pwl(KT88_CURVE, 0)}
{leak}VIN IN_RAW GND DC 0
RL OT_S_HI GND 8
.model DB D(IS=1e-9 N=1.8 RS=0.05 BV=1000)
.model DR D(IS=7.0e-9 N=1.8 RS=0.042 BV=1000 CJO=10p)
.options method=gear reltol=2e-3 abstol=1e-10 itl4=200 gmin=1e-12
"""


NODES = ['B_PLUS', 'B_V1', 'V1_A', 'LTP_K', 'LTP_A1', 'LTP_A2', 'Net-_V1A-K_', 'BIAS_CCS', 'V3_K']


def run(name, s, work):
    cir = Path(work)/(re.sub(r'\W+', '_', name) + '.cir')
    dat = cir.with_suffix('.dat')
    cir.write_text(circuit(s) + '.control\nset wr_singlescale\noption interp\n'
                   f'tran 2m {T_END} 0 200u uic\n'
                   f'wrdata {dat} ' + ' '.join(f'v({n})' for n in NODES) + '\nquit\n.endc\n.end\n')
    p = subprocess.run(['ngspice', '-b', str(cir)], capture_output=True, text=True, timeout=3600)
    if not dat.exists():
        raise RuntimeError(p.stdout[-3000:] + p.stderr[-3000:])
    a = np.loadtxt(dat)
    return a[:, 0], {n: a[:, i+1] for i, n in enumerate(NODES)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    work = tempfile.mkdtemp(prefix='amplikt88-warmup-')
    res, traces = {}, {}
    for name, s in SCENARIOS.items():
        t, v = run(name, s, work)
        k = v['LTP_K']
        i = int(np.argmax(k))
        sink_k = v['Net-_V1A-K_']
        r = {'LTP_K_max_V': float(k[i]), 'at_s': float(t[i]),
             'LTP_K_end_V': float(k[-1]),
             'time_above_180V_s': float(np.sum(np.diff(t)[k[:-1] > VKF_MAX])),
             'V1_A_max_V': float(v['V1_A'].max()), 'B_PLUS_max_V': float(v['B_PLUS'].max()),
             'B_PLUS_end_V': float(v['B_PLUS'][-1]),
             'sink_K_min_V': float(sink_k.min()), 'LTP_K_steady_V': float(k[t > T_END-5].mean()), 'V3_K_end_mA': float(v['V3_K'][-1]*1e3)}
        res[name] = r
        traces[name] = (t, v)
        print(f"{name:18s} LTP_K max {r['LTP_K_max_V']:6.1f} V at {r['at_s']:5.1f} s, "
              f">180 V for {r['time_above_180V_s']:5.1f} s, end {r['LTP_K_end_V']:5.1f} V, "
              f"V1_A max {r['V1_A_max_V']:.0f} V, B+ max {r['B_PLUS_max_V']:.0f} V, "
              f"end {r['B_PLUS_end_V']:.0f} V, KT88 {r['V3_K_end_mA']:.0f} mA", flush=True)
    (OUT/'warmup.json').write_text(json.dumps(res, indent=2) + '\n')
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
        for name, (t, v) in traces.items():
            ax[0].plot(t, v['LTP_K'], label=name)
            ax[1].plot(t, v['V1_A'], label=name)
        ax[0].axhline(VKF_MAX, color='k', ls='--', lw=1)
        ax[0].set_ylabel('LTP cathodes (V)')
        ax[1].set_ylabel('V1 anode = LTP grid (V)')
        ax[1].set_xlabel('time from switch-on (s)')
        ax[0].legend(fontsize=8)
        for a in ax:
            a.grid(alpha=.3)
        fig.tight_layout()
        fig.savefig(OUT/'warmup.png', dpi=110)
    except ImportError:
        pass


if __name__ == '__main__':
    main()
