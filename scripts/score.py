"""Paper Plane / 纸飞机的三十秒 — original instrumental cue, 96 bpm, D major.

All instruments, percussion, air movement and paper textures are synthesized
here. Run with Python 3.11, NumPy and SciPy. No samples or sound fonts.
"""
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, gaussian_filter1d

SR = 48000
N = 30 * SR
BEAT = .625
BAR = 4 * BEAT
TAU = 2 * np.pi
rng = np.random.default_rng(120642)
root = Path(__file__).resolve().parents[1]
out = root/'assets'/'score.wav'
out.parent.mkdir(exist_ok=True)
clock = np.arange(N)/SR
piano, plucks, low, strings, beat, fx = [np.zeros((N, 2)) for _ in range(6)]


def time(sec):
    return np.arange(round(sec*SR))/SR


def filt(x, freq, btype='lowpass', order=2):
    return signal.sosfilt(signal.butter(order, freq, fs=SR, btype=btype, output='sos'), x, axis=0)


def noise(t, lo, hi):
    r = filt(rng.normal(size=t.size), [lo, hi], 'bandpass')
    return r/(np.std(r)+1e-8)


def hz(n):
    return 440*2**((n-69)/12)


def envelope(t, x, y):
    return np.interp(t, x, y)


def place(bus, start, wave, volume=1, pan=0):
    i = round(start*SR)
    a, b = max(i, 0), min(i+len(wave), N)
    if b <= a:
        return
    if wave.ndim == 1:
        pan = (np.asarray(pan)+1)*np.pi*.25
        wave = np.column_stack((wave*np.cos(pan), wave*np.sin(pan)))
    bus[a:b] += volume*wave[a-i:b-i]


def key(at, n, dur, amp, pan=0, lead=False):
    """Two slightly detuned strings, hammer strike, sympathetic resonances."""
    t = time(dur+.52)
    f = hz(n)*rng.uniform(.99956, 1.00044)
    bias = .00016*(f/320)**.45
    w = np.zeros_like(t)
    vel = min(1., amp/.18)
    for i, strength in enumerate((1, .46, .25, .26, .12, .06, .081, .029, .009), 1):
        partial = f*i*np.sqrt(1+bias*i*i)
        if partial > 9900:
            break
        p = rng.uniform(-.2,.2)
        phase = TAU*partial*t+p
        decay = (1.85 if lead else 1.54)*(f/490)**.36*(.72+.24*i+.08*i*i)
        ring = np.exp(-t*decay)*.68+.32*np.exp(-t*decay*.41)
        if i <= 4:
            v = .63*np.sin(phase)+.37*np.sin(phase*1.00155+.35)
        else:
            v = np.sin(phase)
        w += strength*(.73+.27*vel)**(i-1)*v*ring
    w += noise(t, 310, 2800)*(.039+.029*vel)*np.exp(-t*67)
    w *= (1-np.exp(-t*395))*np.exp(-np.maximum(t-dur,0)*12)
    w *= np.minimum(1, np.maximum(0,(t[-1]-t)*40))
    place(piano, at, w, amp*(480/f)**.16, pan)


def pick(at, n, amp, pan=-.45, mute=1.):
    """Soft plucked nylon with position-dependent harmonic cancellation."""
    f = hz(n)*rng.uniform(.999,1.001)
    t = time(1.66/mute)
    loc = rng.uniform(.185,.29)
    p = TAU*f*(t+.00011*(1-np.exp(-27*t)))
    w = np.zeros_like(t)
    for i in range(1,9):
        v = np.sin(np.pi*loc*i)/i**1.29
        w += v*np.cos(i*p)*np.exp(-t*mute*(2.99+.36*i*i))
    w += .028*noise(t,720,4600)*np.exp(-82*t)
    w *= (1-np.exp(-t*610))*np.clip((t[-1]-t)*50,0,1)
    place(plucks, at, w, amp, pan)


def bell(at, n, amp, pan=.4):
    """Short wooden attack and a soft tine a partial above the fundamental."""
    f = hz(n)
    t = time(1.7)
    p = TAU*f*t
    body = np.sin(p)*np.exp(-t*3.05) + .33*np.sin(1.0027*p+.2)*np.exp(-2.97*t)
    body += .24*np.sin(2.012*p)*np.exp(-10*t)+.14*np.sin(3.987*p)*np.exp(-17*t)
    body += .08*np.sin(5.09*p)*np.exp(-24*t)
    w = body*(1-np.exp(-440*t))*np.clip((t[-1]-t)*20,0,1)
    place(plucks, at, w, amp, pan)


def bass(at, n, dur, amp):
    t = time(dur+.21)
    p = TAU*hz(n)*(t+.00051*(1-np.exp(-28*t)))
    w = np.sin(p)+.43*np.sin(2*p)*np.exp(-2*t)+.14*np.sin(3*p)*np.exp(-3*t)
    w += .12*np.sin(4*p)*np.exp(-6*t)
    w *= (1-np.exp(-86*t))*np.exp(-.82*t)*np.exp(-26*np.maximum(t-dur,0))
    place(low,at,w,amp)


def pad(at, chord, dur, amp, shift=0):
    """Chamber-like bow swell with independent pitch wander and slow vibrato."""
    t = time(dur+.92)
    fade = np.minimum(1,t/.49)**1.25 * .5*(1+np.cos(np.pi*np.clip((t-dur+.02)/.93,0,1)))
    for j, n in enumerate(chord):
        f = hz(n+shift)
        for detune, pan in [(-.00325,-.68),(.00277,.69)]:
            v = TAU*f*(t*(1+detune)+.00021*np.sin(TAU*rng.uniform(.28,.5)*t))
            v += .089*np.sin(TAU*rng.uniform(4.7,5.3)*t+rng.uniform(0,TAU))+rng.uniform(0,TAU)
            w = np.zeros_like(v)
            for k, gain in enumerate((1,.49,.235,.133,.112,.066,.047),1):
                w += gain*np.cos(k*v+.37*k)
            w *= fade*(.86+.14*np.cos(2.1*t+j))
            place(strings,at+rng.uniform(-.06,.06),w,amp*(280/f)**.15,pan)


def kick(at, amp):
    t = time(.48)
    p = TAU*(48*t+.91*(1-np.exp(-32*t))+.38*(1-np.exp(-212*t)))
    w = np.tanh(1.62*np.sin(p))*np.exp(-9.6*t)
    w += .19*noise(t,600,3400)*np.exp(-148*t)
    place(beat, at, w*(1-np.exp(-1300*t)), amp)


def hat(at, amp, pan, tail=.05):
    t = time(tail*4)
    w = .6*noise(t,5600,11400)+.22*noise(t,2900,7300)
    w *= (1-np.exp(-t*660))*np.exp(-3.2*t/tail)
    place(beat,at,w,amp,pan)


def rim(at, amp):
    t = time(.31)
    a = sum(np.sin(TAU*k*t)*g for k,g in ((351,.52),(754,.31),(1109,.3),(1993,.23)))
    w = a*np.exp(-45*t)+.35*noise(t,800,6700)*np.exp(-29*t)
    w *= (1-np.exp(-1000*t))
    place(beat,at,w,amp,-.16)
    for dt,pan in ((.009,-.47),(.016,.57),(.025,.09)):
        x = noise(t,900,4800)*np.exp(-t*38)*(1-np.exp(-t*1000))
        place(beat,at+dt,x,amp*.235,pan)


def air(at, dur=1.1, amp=.036, direction=1):
    """A passing sheet of paper. High frequencies vanish first on the way out."""
    t = time(dur)
    p = t/dur
    w = (.74*noise(t,160,880)+.2*noise(t,1080,3300)) * np.sin(np.pi*p)**3
    w += noise(t,3200,8100)*.24*np.sin(np.pi*p)**9
    w += .27*np.sin(TAU*113*(1.27*t-.21*t*t/dur))*np.sin(np.pi*p)**6
    place(fx,at-.51*dur,w,amp,direction*(p-.5)*1.67)


def paper(at, dur, pan):
    t = time(dur)
    body = noise(t,420,3500)*.57 + noise(t,4500,8900)*.25
    mod = .35+.65*abs(noise(t,49,125))
    place(fx,at,body*mod*np.sin(np.pi*t/dur)**3,.055,pan)


def room(x, length=1.76):
    t = time(length)
    ir = np.stack([noise(t,210,5250) for _ in range(2)], axis=1)
    ir *= ((1-np.exp(-t*62))*np.exp(-4.85*t))[:,None]
    ir /= np.sqrt(np.sum(ir*ir,axis=0))
    y = signal.oaconvolve(np.mean(x,axis=1,keepdims=True),ir,axes=0)[:N]
    y[:int(SR*.023)] = 0.
    return y


def delay(x, dt, level):
    n = round(SR*dt)
    y = np.zeros_like(x)
    y[n:,0] = x[:-n,1]
    y[n:,1] = x[:-n,0]
    return y*level




# Four-beat bars enter at 1.5s. Odd bars align to picture changes.
chart = [
 (42,[50,57,62,64],[(0,69,1.2),(1.5,66,.59),(2,64,1.2),(3.5,66,.5)]),
 (43,[50,59,62,69],[(0,71,.84),(1,69,.45),(1.5,74,1.65),(3.5,71,.45)]),
 (42,[50,57,62,66],[(0,69,1.42),(1.5,66,.64),(2.5,62,.72),(3.35,64,.45)]),
 (40,[52,59,62,66],[(0,67,.94),(1,66,.49),(1.5,71,1.28),(3,69,.4),(3.5,67,.37)]),
 (33,[52,57,61,64],[(0,64,2),(2,61,.67),(3,64,.48),(3.5,69,.51)]),
 (35,[50,57,59,66],[(0,74,1.10),(1.5,73,.47),(2,71,.69),(2.75,69,.82),(3.5,66,.46)]),
 (42,[49,57,61,66],[(0,69,1.47),(1.5,73,.46),(2,76,1.53),(3.5,73,.45)]),
 (43,[50,59,62,69],[(0,71,.86),(1,69,.47),(1.5,74,1.38),(3,78,.44),(3.5,76,.41)]),
 (33,[52,57,62,64],[(0,73,.88),(1,71,.45),(1.5,69,.95),(2.5,64,.67),(3.5,66,.44)]),
 (43,[50,57,59,66],[(0,67,.75),(1,71,.45),(1.5,74,.44),(2,76,1.31),(3.5,73,.46)]),
 (38,[50,57,62,66],[(0,74,2.81)]),
]
intensities = [.68,.82,.79,.73,.76,.93,.88,1.,1.,.99,.86]
hit_times = []
for j,(fund,chord,motif) in enumerate(chart):
    start = 1.5+j*BAR
    strength = intensities[j]
    c = chord.copy()
    if j==9:
        pad(start-.25,c,1.21,.016)
        pad(start+1.,[52,57,61,64],1.23,.022)
    else:
        pad(start-.22,c,2.52 if j!=10 else 2.7,.016*strength)
    if 5<=j<=9:
        pad(start-.22,[chord[1],chord[3]],2.44,.0072,12)
    for ix,n in enumerate(c):
        key(start+.014*ix,n,.81 if j!=10 else 2.59,.055*strength,-.47+.21*ix)
    for pos,n,dur in motif:
        a = .144*strength*(1 if pos==0 or pos==1.5 else .87)
        t = start+BEAT*pos+rng.uniform(-.008,.008)
        key(t,n,BEAT*dur,a,.05+(.07 if n>=73 else -.06),True)
        if pos==0 or pos==1.5 or j>=5:
            bell(t+.006,n+12,.022*strength,.3)
        if j in (1,2,5,7,8,9):
            pick(t+.014,n,.045,-.31,1.12)
    if j<10:
        for step in range(8):
            if j==0 and step not in (1,3,6): continue
            idx = (0,1,2,3,1,2,0,1)[step]
            if j==9 and step>=4: c=[52,57,61,64]
            at = start+step*.5*BEAT+(.013 if step%2 else 0.)+rng.uniform(-.006,.006)
            pick(at,c[idx],(.094 if step%2 else .06)*strength,(-.52,.48)[step%2],1.05)
    if j==0:
        bass(start,42,1.38,.102)
    elif j==10:
        bass(start,38,2.3,.195)
    else:
        bass(start,fund,1.27*BEAT,.191*strength)
        bass(start+1.5*BEAT,fund+12,.39*BEAT,.101*strength)
        bass(start+2*BEAT,33 if j==9 else fund,1.12*BEAT,.148*strength)
        if j in (1,2,4,5,6,7,8):
            bass(start+3.45*BEAT,fund+7,.39*BEAT,.104*strength)
    if 1<=j<=9:
        for pos in ([0,2] if j<=4 else [0,1.5,2.5] if j in [5,7] else [0,2,2.75] if j<9 else [0,2]):
            at = start+pos*BEAT
            hit_times.append(at)
            kick(at,(.38 if pos==0 else .29)*strength)
        for pos in [1,3]:
            if j==9 and pos==3:continue
            rim(start+pos*BEAT+.011,(.104 if j<5 else .16)*strength)
        for step in range(8):
            if j in (1,3) and step%2==0: continue
            at = start+.5*BEAT*step+rng.uniform(-.004,.004)
            hat(at,.065*strength*(1 if step%2 else .46),-.3 if step%2 else .48,.13 if step in (3,7) else .071)
            if j in (5,6,7,8) and step in (1,4,5,6):
                hat(at+.25*BEAT+.018,.019,.53,.073)
    if j in (1,5,7):
        t = time(1.62)
        shimmer = noise(t,4900,12800)*np.exp(-4.2*t)*(1-np.exp(-50*t))
        place(beat,start,shimmer,.014,.48)

# First fold, departure, rooftop, banking over the track, final glide.
paper(.058,.23,-.38)
paper(.32,.16,.42)
pad(-.29,[50,57,64],1.4,.011)
for at,n,amp in [(.095,74,.103),(.55,76,.085),(.874,78,.094),(1.185,81,.071)]:
    bell(at,n,amp,.07)
    key(at,n-12,.65,.069,-.26)
for whoosh in [(.97,.92,.022,1),(3.96,1.24,.044,1),(8.91,.92,.035,-1),(13.98,1.34,.045,1),(18.93,1.4,.043,-1),(23.98,1.7,.047,-1),(26.51,1.17,.018,-1)]:
    air(*whoosh)
for j,n in enumerate([62,66,69,76,81,86]):
    pick(26.5+j*BEAT*.5,n,.082-j*.009,-.52+j*.19)
    if j>=3:bell(26.5+j*BEAT*.5,n,.056-j*.005,.06*j)
kick(26.5,.24)
duck = np.ones(N)
for t in hit_times:
    x = time(.4)
    idx = round(t*SR)
    duck[idx:idx+len(x)] -= .145*np.exp(-x*11)*(1.-np.exp(-x*980))
score = piano+plucks
score += delay(filt(score,4300),.75*BEAT,.129)
score += .184*room(score)+.064*room(beat,1.05)
score += filt(strings,3100)+low
score = score*duck[:,None]+beat+fx+room(fx)*.138
score = filt(score,29,'highpass')
score = filt(score,14900)
score *= envelope(clock,[0,.08,28.75,29.24,29.82,30],[0,1,1,.64,.05,0])[:,None]


def lufs(stereo):
    """BS.1770 K weighting at 48 kHz, 400ms blocks with two-stage gate."""
    x = signal.lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],
                       [1.,-1.69065929318241,.73248077421585],stereo,axis=0)
    x = signal.lfilter([1.,-2.,1.],[1.,-1.99004745483398,.99007225036621],x,axis=0)
    power = np.mean((x*x).sum(axis=1).reshape(-1,SR//10),axis=1)
    blocks = np.convolve(power,np.ones(4)/4,'valid')
    blocks = blocks[blocks>10**((-70+.691)/10)]
    kept = blocks[blocks>.1*np.mean(blocks)]
    return -.691+10*np.log10(np.mean(kept))


def master(x):
    for _ in range(3):
        x *= 10**((-16-lufs(x))/20)
        peaks = maximum_filter1d(np.max(np.abs(x),axis=1),size=1301)
        gain = np.minimum(1.,.795/(peaks+1e-9))
        x *= gaussian_filter1d(gain,150)[:,None]
    return np.clip(x,-.818,.818)


audio = master(score)
peak = np.max(np.abs(signal.resample_poly(audio,4,1,axis=0)))
print('LUFS %.2f, true peak %.2f dBTP, %d samples, stereo, %d Hz' %
      (lufs(audio),20*np.log10(peak),len(audio),SR))
write(out,SR,np.round(audio*32767).astype(np.int16))
