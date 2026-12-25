#!/usr/bin/env python3
"""Візуалізація польоту супутника на низькій навколоземній орбіті (LEO).

Ліворуч  - Земля з космосу і кільце орбіти (у справжньому масштабі).
Праворуч - карта світу, на якій супутник малює свій слід.

Встановлення:   pip install numpy matplotlib
Запуск:         python leo_orbit.py
Приклади:       python leo_orbit.py --alt 420 --inc 51.6
                python leo_orbit.py --lat 49.84 --lon 24.03 --name Львів
                python leo_orbit.py --save orbit.gif --seconds 20

Керування:      тягни глобус мишею - повернути, пробіл - пауза.

Модель свідомо проста: кругла Земля, колова орбіта, без атмосфери і без
повільного дрейфу площини орбіти (для LEO це кілька градусів на добу).
"""
import argparse
import base64
import time
import zlib

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle
from matplotlib.widgets import Button, Slider

R_EARTH = 6371.0            # радіус Землі, км
MU = 398600.4418            # гравітаційний параметр Землі, км^3/с^2
W_EARTH = 7.2921159e-5      # швидкість обертання Землі, рад/с
PTS = 240                   # точок на один виток

BG, OCEAN, LAND, GRID = "#191919", "#20262d", "#a3a9b0", "#343a41"
INK, MUTED = "#efefef", "#9c9c9c"
SAT, ZONE, OBS = "#e76624", "#00a888", "#338ced"

PRESETS = {                 # назва: (висота, км; нахил, градуси)
    "МКС": (420, 51.6),
    "Нахил 53°": (550, 53.0),
    "Майже полярна": (600, 97.8),
    "Екваторіальна": (550, 0.0),
}
FRAME_LABELS = {            # чи їде камера із Землею -> що зробить кнопка
    False: "Камера: обертатися із Землею",
    True: "Камера: стояти в космосі",
}


# ---------------------------------------------------------------- геометрія --

def unit(lat, lon):
    """Широта і довгота (радіани) -> точка на сфері радіуса 1."""
    return np.stack([np.cos(lat) * np.cos(lon),
                     np.cos(lat) * np.sin(lon),
                     np.sin(lat) * np.ones_like(lon)], axis=-1)


def spin(p, angle):
    """Поворот точок навколо осі Землі."""
    c, s = np.cos(angle), np.sin(angle)
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    return np.stack([c * x - s * y, s * x + c * y, z], axis=-1)


def orbit_point(u, inc):
    """Напрямок на супутник у нерухомому просторі.

    u - скільки супутник пройшов по колу від екватора, inc - нахил орбіти.
    """
    return np.stack([np.cos(u),
                     np.sin(u) * np.cos(inc),
                     np.sin(u) * np.sin(inc)], axis=-1)


def to_latlon(p):
    """Точка, прив'язана до Землі -> широта і довгота в градусах."""
    return (np.degrees(np.arcsin(np.clip(p[..., 2], -1, 1))),
            np.degrees(np.arctan2(p[..., 1], p[..., 0])))


def small_circle(center, radius, n=181):
    """Коло на поверхні сфери: центр (одиничний вектор) і кутовий радіус."""
    helper = np.array([0.0, 0.0, 1.0]) if abs(center[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    a = np.cross(center, helper)
    a /= np.linalg.norm(a)
    b = np.cross(center, a)
    t = np.linspace(0, 2 * np.pi, n)[:, None]
    return np.cos(radius) * center + np.sin(radius) * (np.cos(t) * a + np.sin(t) * b)


def break_wraps(lat, lon):
    """Розриває лінію там, де вона перескакує через край карти."""
    jump = np.where(np.abs(np.diff(lon)) > 180)[0] + 1
    return np.insert(lon, jump, np.nan), np.insert(lat, jump, np.nan)


def load_coast():
    """Берегова лінія: Natural Earth 1:110m (суспільне надбання), спрощена."""
    raw = np.frombuffer(zlib.decompress(base64.b64decode(COAST)), dtype="<i2")
    pts = raw.reshape(2, -1).T.astype(float)
    pts[pts[:, 0] > 5000] = np.nan
    return pts[:, 0] / 10, pts[:, 1] / 10       # довгота, широта


# ------------------------------------------------------------------- модель --

class Satellite:
    """Стан системи: де супутник на своєму колі і як повернута Земля."""

    def __init__(self, alt, inc_deg, lat, lon, min_el):
        self.min_el = np.radians(min_el)
        self.obs = unit(np.radians(lat), np.radians(lon))
        self.obs_lat, self.obs_lon = np.radians(lat), np.radians(lon)
        self.configure(alt, inc_deg)
        self.restart()

    def configure(self, alt, inc_deg):
        self.alt, self.inc = alt, np.radians(inc_deg)
        self.a = R_EARTH + alt
        self.period = 2 * np.pi * np.sqrt(self.a ** 3 / MU)     # с
        self.n = 2 * np.pi / self.period                        # рад/с
        self.speed = self.n * self.a                            # км/с
        self.shift = np.degrees(W_EARTH * self.period)          # градусів за виток
        # кутовий радіус зони, з якої супутник видно над горизонтом
        self.zone = np.arccos(np.cos(self.min_el) * R_EARTH / self.a) - self.min_el

    def restart(self):
        """Старт над екватором, підібраний так, щоб перший проліт ішов до спостерігача."""
        self.t, self.u = 0.0, 0.0
        ratio = np.sin(self.obs_lat) / max(np.sin(self.inc), 1e-9)
        u_hit = np.arcsin(np.clip(ratio, -1, 1)) % (2 * np.pi)
        p = orbit_point(u_hit, self.inc)
        self.theta = np.arctan2(p[1], p[0]) - self.obs_lon - W_EARTH * u_hit / self.n

    def step(self, dt):
        self.t += dt
        self.u += self.n * dt               # супутник біжить по своєму колу
        self.theta += W_EARTH * dt          # Земля крутиться під ним

    def ground(self, ago):
        """Точка на Землі під супутником `ago` секунд тому (від'ємне - майбутнє)."""
        p = orbit_point(self.u - self.n * ago, self.inc)
        return spin(p, -(self.theta - W_EARTH * ago))

    def elevation(self):
        """Кут місця супутника для спостерігача, градуси (менше 0 - під горизонтом)."""
        d = self.ground(np.array(0.0)) * self.a - self.obs * R_EARTH
        return np.degrees(np.arcsin(d @ self.obs / np.linalg.norm(d)))


# --------------------------------------------------------------- зображення --

class View:
    def __init__(self, sat, args):
        self.sat, self.args = sat, args
        self.paused, self.follow_earth, self.drag = False, False, None
        self.last = None
        self.cam_el = np.radians(24)
        self.cam_az = np.radians(35)

        mpl.rcParams.update({"font.size": 10, "text.color": INK,
                             "axes.labelcolor": MUTED, "toolbar": "None"})
        self.fig = plt.figure(figsize=(15, 8.2), facecolor=BG)
        if self.fig.canvas.manager:
            self.fig.canvas.manager.set_window_title("Політ супутника на LEO")

        lon, lat = load_coast()
        self.coast = unit(np.radians(lat), np.radians(lon))
        self._build_globe()
        self._build_map(lon, lat)
        self._build_stats()
        self._build_controls()

        c = self.fig.canvas
        c.mpl_connect("button_press_event", self.on_press)
        c.mpl_connect("button_release_event", lambda e: setattr(self, "drag", None))
        c.mpl_connect("motion_notify_event", self.on_move)
        c.mpl_connect("key_press_event", lambda e: e.key == " " and self.toggle_pause())

    # -- глобус --
    def _build_globe(self):
        ax = self.globe = self.fig.add_axes([0.015, 0.235, 0.40, 0.70])
        ax.set(xlim=(-1.22, 1.22), ylim=(-1.22, 1.22), aspect="equal")
        ax.axis("off")
        ax.add_patch(Circle((0, 0), 1, fc=OCEAN, ec=GRID, lw=1, zorder=1))

        grid = []
        gap = np.full((1, 3), np.nan)
        t = np.linspace(-np.pi, np.pi, 121)
        for la in range(-60, 61, 30):
            grid += [unit(np.radians(float(la)), t), gap]
        for lo in range(0, 360, 30):
            grid += [unit(t[30:91], np.full(61, np.radians(lo))), gap]
        self.grid = np.vstack(grid)

        def line(**kw):
            return ax.plot([], [], **kw)[0]
        self.g_grid = line(color=GRID, lw=0.7, zorder=2)
        self.g_coast = line(color=LAND, lw=1.0, zorder=3)
        self.g_old = line(color=SAT, lw=1.0, alpha=0.40, zorder=4)
        self.g_now = line(color=SAT, lw=1.6, alpha=0.85, zorder=4)
        self.g_zone = line(color=ZONE, lw=2.0, zorder=5)
        self.g_ring = line(color=INK, lw=1.6, zorder=6)
        self.g_ring_back = line(color=INK, lw=1.0, ls=(0, (2, 3)), alpha=0.35, zorder=6)
        self.g_beam = line(color=OBS, lw=2.0, zorder=7)
        self.g_obs = line(color=OBS, marker="o", ms=8, mec=BG, mew=1.5, ls="", zorder=7)
        self.g_sat = line(color=SAT, marker="o", ms=12, mec=BG, mew=2, ls="", zorder=8)
        self.g_title = self.fig.text(0.215, 0.955, "", ha="center", fontsize=12)

    # -- карта --
    def _build_map(self, lon, lat):
        ax = self.map = self.fig.add_axes([0.455, 0.40, 0.53, 0.535], facecolor=OCEAN)
        ax.set(xlim=(-180, 180), ylim=(-90, 90), aspect="equal",
               xticks=range(-120, 121, 60), yticks=range(-60, 61, 30))
        ax.xaxis.set_major_formatter(lambda v, _: f"{abs(v):.0f}°" + ("W" if v < 0 else "E" if v > 0 else ""))
        ax.yaxis.set_major_formatter(lambda v, _: f"{abs(v):.0f}°" + ("S" if v < 0 else "N" if v > 0 else ""))
        ax.tick_params(colors=MUTED, length=0, labelsize=9)
        ax.grid(color=GRID, lw=0.7)
        ax.set_axisbelow(True)
        for s in ax.spines.values():
            s.set_color(GRID)

        ax.plot(lon, lat, color=LAND, lw=0.9)
        self.m_next = ax.plot([], [], color=SAT, lw=1.2, ls=(0, (1, 3)))[0]
        self.m_old = ax.plot([], [], color=SAT, lw=1.1, alpha=0.40)[0]
        self.m_now = ax.plot([], [], color=SAT, lw=2.2)[0]
        self.m_zone = ax.plot([], [], color=ZONE, lw=2.0)[0]
        la, lo = np.degrees(self.sat.obs_lat), np.degrees(self.sat.obs_lon)
        ax.plot(lo, la, "o", color=OBS, ms=8, mec=BG, mew=1.5, zorder=6)
        ax.annotate(self.args.name, (lo, la), (8, 6), textcoords="offset points",
                    fontsize=10, zorder=6)
        self.m_sat = ax.plot([], [], "o", color=SAT, ms=12, mec=BG, mew=2, zorder=7)[0]
        self.m_title = self.fig.text(0.72, 0.955, "", ha="center", fontsize=12)

        handles = [
            (mpl.lines.Line2D([], [], color=INK, lw=1.6), "орбіта"),
            (mpl.lines.Line2D([], [], color=SAT, marker="o", lw=2.2, ms=8), "супутник і слід цього витка"),
            (mpl.lines.Line2D([], [], color=SAT, lw=1.1, alpha=0.5), "попередні витки"),
            (mpl.lines.Line2D([], [], color=SAT, lw=1.2, ls=(0, (1, 3))), "наступний виток"),
            (mpl.lines.Line2D([], [], color=ZONE, lw=2), "звідси супутник видно"),
        ]
        self.fig.legend(*zip(*handles), loc="center", bbox_to_anchor=(0.72, 0.352), ncol=5,
                        frameon=False, fontsize=9, labelcolor=MUTED, handlelength=1.8,
                        columnspacing=1.6)

    # -- числа --
    def _build_stats(self):
        self.stats = {}
        labels = ["Час у польоті", "Швидкість", "Один виток", "Зсув на екваторі",
                  "Ширина зони", f"{self.args.name}: кут місця"]
        for x, name in zip(np.linspace(0.455, 0.893, len(labels)), labels):
            self.fig.text(x, 0.305, name, fontsize=9, color=MUTED)
            self.stats[name] = self.fig.text(x, 0.262, "", fontsize=13)
        self.el_label = labels[-1]

    # -- керування --
    def _build_controls(self):
        def slider(y, label, lo, hi, val, fmt, step):
            ax = self.fig.add_axes([0.135, y, 0.25, 0.025])
            s = Slider(ax, label, lo, hi, valinit=val, valfmt=fmt, valstep=step,
                       color=OBS, track_color=GRID, initcolor="none",
                       handle_style={"facecolor": INK, "edgecolor": BG, "size": 11})
            s.label.set_color(MUTED)
            s.valtext.set_color(INK)
            return s
        a = self.args
        self.s_alt = slider(0.170, "Висота", 200, 2000, a.alt, "%d км", 10)
        self.s_inc = slider(0.130, "Нахил орбіти", 0, 180, a.inc, "%.1f°", 0.1)
        self.s_rate = slider(0.090, "1 секунда =", 0.5, 20, a.rate, "%.1f хв", 0.5)
        self.s_tail = slider(0.050, "Витків на екрані", 1, 16, a.tail, "%d", 1)
        for s in (self.s_alt, self.s_inc):
            s.on_changed(lambda _: self.sat.configure(self.s_alt.val, self.s_inc.val))

        def button(x, y, w, text, action):
            b = Button(self.fig.add_axes([x, y, w, 0.05]), text, color="#2b3138", hovercolor="#3a424b")
            b.label.set_color(INK)
            for s in b.ax.spines.values():
                s.set_visible(False)
            b.on_clicked(lambda _: action())
            return b
        self.b_pause = button(0.455, 0.145, 0.125, "Пауза", self.toggle_pause)
        self.b_frame = button(0.59, 0.145, 0.26, FRAME_LABELS[False], self.toggle_frame)
        self.b_reset = button(0.86, 0.145, 0.125, "Спочатку", self.sat.restart)
        self.b_presets = [
            button(0.455 + 0.135 * i, 0.05, 0.125, name, lambda n=name: self.on_preset(n))
            for i, name in enumerate(PRESETS)]
        self.fig.text(0.455, 0.112, "Готові орбіти", fontsize=9, color=MUTED)

    def on_preset(self, name):
        alt, inc = PRESETS[name]
        self.s_alt.set_val(alt)
        self.s_inc.set_val(inc)
        self.sat.restart()

    def toggle_pause(self):
        self.paused = not self.paused
        self.b_pause.label.set_text("Далі" if self.paused else "Пауза")
        self.fig.canvas.draw_idle()

    def toggle_frame(self):
        self.follow_earth = not self.follow_earth
        # лишаємо той самий ракурс, міняємо лише те, за чим їде камера
        self.cam_az += -self.sat.theta if self.follow_earth else self.sat.theta
        self.b_frame.label.set_text(FRAME_LABELS[self.follow_earth])
        self.fig.canvas.draw_idle()

    def on_press(self, e):
        if e.inaxes is self.globe:
            self.drag = (e.x, e.y, self.cam_az, self.cam_el)

    def on_move(self, e):
        if self.drag and e.x is not None:
            x, y, az, el = self.drag
            self.cam_az = az - (e.x - x) * 0.006
            self.cam_el = np.clip(el - (e.y - y) * 0.006, -1.5, 1.5)

    # -- кадр --
    def project(self, p):
        """Вид збоку, як на фото здалеку. Повертає x, y і чи сховано за Землею."""
        az = self.cam_az + (self.sat.theta if self.follow_earth else 0.0)
        ca, sa, ce, se = np.cos(az), np.sin(az), np.cos(self.cam_el), np.sin(self.cam_el)
        x = p @ np.array([-sa, ca, 0.0])
        y = p @ np.array([-se * ca, -se * sa, ce])
        depth = p @ np.array([ce * ca, ce * sa, se])
        return x, y, (depth < 0) & (np.hypot(x, y) < 1.0001)

    def draw_front(self, line, p, back=None):
        x, y, hidden = self.project(p)
        line.set_data(np.where(hidden, np.nan, x), y)
        if back is not None:
            back.set_data(np.where(hidden, x, np.nan), y)

    def update(self, dt_real):
        s = self.sat
        if not self.paused:
            s.step(dt_real * self.s_rate.val * 60)
        tail = int(self.s_tail.val)

        # слід на землі: цей виток, старі витки, майбутній виток
        now = s.ground(np.linspace(s.period, 0, PTS))
        old = s.ground(np.linspace(tail * s.period, s.period, PTS * max(tail - 1, 1)))
        ahead = s.ground(np.linspace(0, -s.period, PTS))
        under = now[-1]
        zone = small_circle(under, s.zone)

        # глобус: усе, що на поверхні, обертається разом із Землею
        def fixed(p):
            return spin(p, s.theta)
        self.draw_front(self.g_grid, fixed(self.grid))
        self.draw_front(self.g_coast, fixed(self.coast))
        self.draw_front(self.g_now, fixed(now))
        self.draw_front(self.g_old, fixed(old))
        self.draw_front(self.g_zone, fixed(zone))
        self.draw_front(self.g_obs, fixed(s.obs)[None])
        scale = s.a / R_EARTH
        ring = orbit_point(np.linspace(0, 2 * np.pi, 361), s.inc) * scale
        self.draw_front(self.g_ring, ring, self.g_ring_back)
        pos = orbit_point(np.array([s.u]), s.inc) * scale
        x, y, hidden = self.project(pos)
        self.g_sat.set_data(x, y)
        self.g_sat.set_alpha(0.3 if hidden[0] else 1.0)

        el = s.elevation()
        visible = el >= np.degrees(s.min_el)
        if visible:
            self.draw_front(self.g_beam, np.linspace(fixed(s.obs), pos[0], 30))
        else:
            self.g_beam.set_data([], [])

        # карта
        for line, p in ((self.m_now, now), (self.m_old, old), (self.m_next, ahead), (self.m_zone, zone)):
            line.set_data(*break_wraps(*to_latlon(p)))
        lat, lon = to_latlon(under)
        self.m_sat.set_data([lon], [lat])

        # підписи
        self.g_title.set_text("Камера їде із Землею: видно, як орбіта сповзає на захід" if self.follow_earth
                              else "Орбіта стоїть на місці, Земля обертається під нею")
        self.m_title.set_text(f"Кожен виток лягає на {s.shift:.1f}° західніше за попередній")
        h, m = divmod(int(s.t // 60), 60)
        values = [f"{h} год {m:02d} хв", f"{s.speed:.2f} км/с", f"{s.period / 60:.1f} хв",
                  f"{np.radians(s.shift) * R_EARTH:.0f} км",
                  f"{2 * s.zone * R_EARTH:.0f} км",
                  f"{el:.0f}°, видно" if visible else "не видно"]
        for text, v in zip(self.stats.values(), values):
            text.set_text(v)

    # -- живе вікно --
    def run(self):
        """Карту, сітку і кнопки малюємо раз, а щокадру - лише те, що рухається."""
        self.moving = [a for a in vars(self).values()
                       if isinstance(a, mpl.lines.Line2D)] + list(self.stats.values())
        self.moving += [self.g_title, self.m_title]
        self.moving.sort(key=lambda a: a.get_zorder())
        for a in self.moving:
            a.set_animated(True)
        self.backdrop = None
        canvas = self.fig.canvas
        canvas.mpl_connect("draw_event", self.on_draw)
        self.timer = canvas.new_timer(interval=25)
        self.timer.add_callback(self.tick)
        self.timer.start()
        plt.show()

    def on_draw(self, _):
        self.backdrop = self.fig.canvas.copy_from_bbox(self.fig.bbox)
        self.draw_moving()

    def draw_moving(self):
        for a in self.moving:
            self.fig.draw_artist(a)

    def tick(self):
        now = time.perf_counter()
        dt = min(now - self.last, 0.2) if self.last else 0.0
        self.last = now
        self.update(dt)
        if self.backdrop is not None:
            self.fig.canvas.restore_region(self.backdrop)
            self.draw_moving()
            self.fig.canvas.blit(self.fig.bbox)


def parse_args():
    p = argparse.ArgumentParser(description="Політ супутника на LEO: глобус і слід на карті")
    p.add_argument("--alt", type=float, default=550, help="висота орбіти, км (200-2000)")
    p.add_argument("--inc", type=float, default=53.0, help="нахил орбіти, градуси (0-180)")
    p.add_argument("--rate", type=float, default=3, help="хвилин польоту за 1 секунду на екрані")
    p.add_argument("--tail", type=int, default=3, help="скільки витків показувати (1-16)")
    p.add_argument("--lat", type=float, default=50.45, help="широта спостерігача")
    p.add_argument("--lon", type=float, default=30.52, help="довгота спостерігача")
    p.add_argument("--name", default="Київ", help="підпис спостерігача")
    p.add_argument("--min-el", type=float, default=0, help="мінімальний кут місця для зони видимості")
    p.add_argument("--save", metavar="FILE.gif", help="записати GIF замість відкриття вікна")
    p.add_argument("--seconds", type=float, default=20, help="тривалість GIF")
    a = p.parse_args()
    if not 200 <= a.alt <= 2000:
        p.error("--alt має бути від 200 до 2000 км")
    if not 0 <= a.inc <= 180:
        p.error("--inc має бути від 0 до 180 градусів")
    return a


def main():
    args = parse_args()
    if args.save:
        plt.switch_backend("Agg")
    sat = Satellite(args.alt, args.inc, args.lat, args.lon, args.min_el)
    view = View(sat, args)

    if args.save:
        fps = 12
        anim = FuncAnimation(view.fig, lambda _: view.update(1 / fps),
                             frames=int(args.seconds * fps), init_func=lambda: None)
        anim.save(args.save, writer=PillowWriter(fps=fps), dpi=70,
                  savefig_kwargs={"facecolor": BG})
        print("Збережено:", args.save)
        return
    if mpl.get_backend().lower() == "agg":
        raise SystemExit("Немає графічного вікна. Встанови: pip install PyQt6 "
                         "(або запусти з --save orbit.gif)")
    view.run()


# Берегова лінія, стиснута (щоб скрипт працював офлайн одним файлом).
COAST = """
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
"""

if __name__ == "__main__":
    main()
