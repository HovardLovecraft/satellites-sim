---
title: Kinds of orbits and what each is for
lede: Why do some satellites fly a few hundred kilometres up, and others almost 36,000 km away?
short: Kinds of orbits
---

So far we took the orbit as given and asked what follows from it. Now we turn the question around. You
want to photograph fields, connect villages to the internet, guide ships or send TV to a whole
continent. Which orbit do you choose?

After this lesson you will be able to explain why no single orbit is best, why cameras in space like to
work at half past ten in the morning, why your neighbour's TV dish never moves, why nothing can hover
over Kyiv, and why one company needs thousands of satellites for a job that three can do.

## 1. High or low: what you gain and what you pay

Suppose you may launch one satellite, and two people want to talk through it. Each of them needs the
satellite above their horizon, so both must be inside its footprint. How high should it fly?

**Higher, because of the footprint.** From 550 km a satellite sees 4% of Earth, and it connects people
up to about 5,100 km apart. From 35,786 km it sees 42%, and they can be 18,100 km apart.

**Lower, because of the delay.** A radio signal travels at the speed of light, 299,792 km/s. That
seems instant, but it is not. To somebody straight below a satellite at 35,786 km the signal flies
35,786 km up and 35,786 km down:

2 × 35,786 ÷ 299,792 ≈ 0.239 s ≈ **239 ms** (milliseconds, thousandths of a second)

That is one way. You ask a question, and the answer has to come back the same way, so you hear it after
0.48 s at best. People take such a pause for hesitation and start to talk at the same time. At 550 km
the signal needs 3.7 ms. The time from sending to receiving is called **latency**.
(The ping that a computer shows is the time there and back, so it contains the latency twice.)

**Lower, because of the signal.** A radio signal spreads out like the light of a bulb. Twice as far
away the same power covers an area 2 × 2 = 4 times larger, so each dish catches 4 times less. The
distance from 550 to 35,786 km is 65 times longer, and the signal is 65 × 65 ≈ 4,200 times weaker. So
far satellites need stronger transmitters and larger dishes, on both ends.

{{ sim: orbit-trade-off }}

**What to look for.** Start with *Geostationary* and watch one question and its answer crawl through
space. Then press *Starlink*: the signal is there at once, but the two people had to move much closer
together. Nothing you do with the slider gives you both the large footprint and the short delay.

The marks on the ruler come from a recommendation for telephone networks: below 150 ms one way, most
conversations are not disturbed, and above 400 ms a network should not be planned at all (source:
[ITU-T G.114](https://www.itu.int/rec/T-REC-G.114), from the International Telecommunication Union). A
geostationary satellite lies in between: usable, but you notice it.

There is one more price of flying low. A low satellite does not stay. At 550 km it crosses your sky in
12 minutes at most, so for a service that never stops you need the next one, and the next one. We will
count them in section 7.

Engineers divide the space around Earth into a few regions. You know two of them already, LEO and GEO.
Here is the whole map:

{{ figure: orbits-to-scale | The regions drawn to scale, as if all orbits lay in one flat sheet. The grey ring is all of LEO, where 95 of 100 satellites fly. }}

As of January 2027 there are about 17,400 working satellites: about 16,500 in LEO, 260 in the middle
and 570 at the geostationary altitude
(source: [Jonathan McDowell](https://planet4589.org/space/stats/oactive.html), an astronomer who keeps
the best-known public list).

## 2. Low Earth orbit: close to everything

Why do 95% of all satellites crowd into the thin grey ring? Because nearly everything gets easier when
you are close:

- **A camera sees more detail.** Half the distance, and the same camera shows things half the size.
- **The signal is strong**, so a phone-sized or book-sized antenna may be enough, and the delay is short.
- **It is cheap to reach.** One rocket can carry dozens of small satellites there.
- **It cleans itself.** In lesson 1 you saw that below 600 km drag removes a dead satellite within
  several years.

The price is the small footprint, the short passes and, in the lowest part, drag.

Who works here? The ISS, because people and supplies have to get there and back. Internet satellites such
as Starlink, because of the delay. And most satellites that look at Earth: for weather, maps, farming
and the military. Many of those use one special kind of low orbit.

## 3. Sun-synchronous orbit: always the same light

You photograph the same field again and again, and you want to know whether the wheat is drying out. One
picture is taken at 10:30, the next one at 17:00. The shadows are long, the light is yellow, and the
whole picture is darker. Did the field change, or only the light? To compare pictures you need the same
lighting every time.

Doesn't a satellite come at the same time anyway? Remember that the orbit plane keeps its direction among
the stars. But Earth goes around the Sun once a year, so the direction to the Sun changes: 360° in 365
days, or almost **1° a day**. A plane that stands still meets the Sun at a different angle every day:

{{ figure: fixed-and-turning-plane | Earth on its way around the Sun, seen from the north. The white line is the orbit plane, seen edge-on. (Not to scale.) }}

In hours it looks like this. Earth turns 15° in an hour, so 1° is 4 minutes. With a plane that stands
still, the satellite comes 4 minutes earlier every day. After a month that is 2 hours, and after three
months 6 hours: the picture that used to be taken at 10:30 in the morning is now taken at 4:30, in the
dark.

The cure is a plane that turns too, by the same 1° a day, and to the same side. Then the satellite crosses
each latitude at the same local time on every lap. This is a **sun-synchronous orbit**, or **SSO**.

What could turn it? Not an engine: that would take far too much fuel. Earth does it for free. It is a
little thicker around the equator, and this slowly turns orbit planes. How fast, and to which side,
depends on the altitude and the inclination. To follow the Sun by 1° a day, the plane must be tilted a
little past the poles: about 97° to 99° for the usual altitudes. This is why so many satellites fly
slightly westward, as you saw in the table of lesson 2. (Why the thick equator turns the plane is the
most beautiful part of lesson 4.)

It is a lucky deal. An inclination of 98° is almost over the poles, so while Earth turns under the plane,
the satellite sees nearly every place on Earth. And it sees all of them in the same light.

A real example is **Sentinel-2**, the European satellites that photograph all land on Earth. They fly
786 km up, at 98.6°, with a lap of 100.6 minutes, and cross the equator on their way south at 10:30 local
time. Why 10:30? Earlier the Sun is too low, and later in the day clouds build up
(source: [Copernicus](https://sentiwiki.copernicus.eu/web/s2-mission), the European programme that runs
them).

Another popular choice is 6:00 and 18:00. The plane then runs along the border between day and night, and
the satellite is in sunlight almost all the time. This is good for its solar panels, and for radar, which
brings its own "light" and does not care about shadows.

## 4. Medium Earth orbit: navigation

**Medium Earth orbit**, or **MEO**, is everything between LEO and GEO. It is a huge space, and it is almost
empty: about 260 satellites. A few of them carry internet traffic, but the best-known ones tell you
where you are. Such a system is called a **GNSS**, a global navigation satellite system. GPS is the
American one. The European one is Galileo, 23,222 km up
(source: [ESA](https://www.esa.int/Applications/Satellite_navigation/Galileo/Galileo_satellites)).

Why there? For a position your phone has to hear at least four satellites at the same moment. (Lesson 8
explains why four.) And this must work everywhere, always.

- **In LEO** each satellite sees only 4% of Earth. To have four above every place at every moment you
  would need hundreds.
- **In GEO** the footprints are large, but all satellites stand above the equator. From Oslo you would see
  them all low in the south, and from the North Pole none at all.
- **In between**, at 20,200 km, one satellite sees 38% of Earth, and the orbits can be tilted, by 55°, so
  that the north and the south get their share. 24 satellites are enough.

The altitude of GPS has another neat feature. One lap takes half a sidereal day, so after two laps Earth has
turned exactly once, and the satellite flies over the same places again, every day.

And why is the rest so empty? One reason is that the magnetic field of Earth holds fast particles there, in
two thick rings called the **Van Allen belts** (source:
[ESA](https://www.esa.int/articles/here-there-be-radiation-dragons)). They damage electronics, so
satellites in MEO need special protection. Lesson 5 comes back to this.

## 5. Geostationary orbit: a tower 36,000 km high

Everything that we have seen so far rises and sets. An antenna must follow it or listen in all directions.
For TV this is a problem: nobody wants a motor on the roof. Can a satellite simply stand still in the sky?

It can't stand still: it would fall. But it can go around at the speed at which Earth turns. From lesson 1
you know that one altitude gives one period, so there is exactly one altitude for this: 35,786 km, where a
lap takes one sidereal day. Fly east there, above the equator, and you stay above the same spot for
years. (With small burns now and then, because the Moon and the Sun pull at the satellite too.)

Then why not park a satellite above Kyiv?

{{ figure: no-hovering-over-kyiv | Three circles, seen edge-on. Every orbit must go around the centre of Earth. (The orbits are drawn much too small.) }}

Because every orbit plane passes through the centre of Earth. A circle that stays above 50° north does
not go around the centre: gravity would pull the satellite out of it at once, towards the equator. A tilted
circle does pass over Kyiv, but half a lap later it is above 50° south. **Only above the equator can a
satellite stand still.**

So all geostationary satellites share one circle, and from Kyiv you have to look south to see it. How
high? For a satellite straight south of you, the elevation from Kyiv is 32°, three fists above the
horizon. The farther north you live, the lower it is: 22° in Oslo, 3° in Longyearbyen on Svalbard. Beyond
81.3° north or south there is nothing above the horizon at all.

{{ sim: dish-angle }}

**What to look for.** In the picture of the sky all geostationary satellites stand on one arc. Your dish
points at one place on it, and that place never moves. Press *Hotbird* and then *Astra 4A*: to change the
satellite you turn the dish along the arc. Then pull your latitude up to
90° and watch the arc sink below the horizon.

- **Go to Quito**, and press *At your longitude*. The satellite is straight overhead, and dishes there
  point at the sky like bowls.
- **Cross the equator.** In Sydney the arc is in the north.

You can use this outside. In a town, look at the dishes on the houses: they all point to the same part of
the sky, and in the northern half of the world that is roughly south. (A dish looks lower than its
satellite, because most home dishes catch the signal at a slant.)

One satellite that never moves, 42% of Earth in view, and no gaps: this is why TV, weather pictures of a
whole continent and links to ships still come from GEO. Three such satellites, spread evenly around the
equator, cover everything except the far north and south. The writer Arthur C. Clarke described this in
[1945](https://lakdiva.org.lk/clarke/1945ww/), twelve years before the first satellite. The price you
know from section 1: a weak signal and half a second between question and answer.

## 6. Highly elliptical orbit: a long look at the north

For the far north GEO is no good. In Murmansk or on Svalbard the satellite stands so low that a hill or a
house hides it, and at the North Pole it is below the horizon. LEO satellites do pass there, but only for minutes.
Can a satellite hang above the north for hours?

Not in a circle. But remember the ellipse from lesson 1: a satellite is fast at perigee and slow at apogee.
So put the apogee above the north, and make it very high:

{{ figure: lingering-at-apogee | The Molniya orbit, to scale, seen straight from the side. There is half an hour between two dots. }}

This is a **highly elliptical orbit**, or **HEO**. The most famous one is called **Molniya**, "lightning" in
Russian, after the satellites that used it first, in 1965
(source: [Wikipedia](https://en.wikipedia.org/wiki/Molniya_orbit)). It is tilted by 63.4°, and one lap
takes 12 hours. At perigee, 600 km above the south, the satellite races at 10 km/s. At apogee, 39,800 km
above the north, it crawls at 1.5 km/s. Out of 12 hours it spends 11 north of the equator, and for about 8
it is high enough to serve the whole north. Then the next satellite takes over: three of them, 8 hours
each, make a full day.

(The inclination of 63.4° is no accident. At any other one the thick equator of Earth would slowly turn
the ellipse in its plane, and the apogee would leave the north.)

This is not only history. In August 2024 Norway launched two satellites for internet and communication in the
Arctic, with an orbit between 8,100 and 43,500 km and a lap of 16 hours
(source: [eoPortal](https://www.eoportal.org/satellite-missions/asbm)). This orbit is so high that two
satellites are enough.

HEO has its price too: the satellite moves, so a large antenna has to follow it, and the delay is as long
as from GEO.

## 7. Constellations: many satellites, one service

Back to LEO. You want the short delay, but one satellite at 550 km leaves. What now? Launch more of them. A
group of satellites that works together as one service is a **constellation**. How many do you need?

First, the footprint. Close to the horizon houses and trees are in the way, so an internet antenna needs a
minimum elevation. For Starlink above 500 km the US licence names 25°, at least for one of its newer
frequency bands (source: [FCC](https://docs.fcc.gov/public/attachments/DA-26-36A1.txt), the US regulator).
From 550 km this leaves a footprint with a radius of 941 km, which is 8.45° seen from the centre of Earth. One satellite now covers only 0.5% of Earth, and
crosses it in four and a half minutes.

Now put more satellites in the same orbit, one behind the other, like beads on a string:

1. Each footprint is 2 × 8.45 = 16.9° across.
2. The whole circle is 360°, and 360 ÷ 16.9 = 21.3.
3. So you need at least **22 satellites** before the footprints touch and the chain has no gaps.

Somebody under this chain has a satellite all the time. But Earth turns, and carries them out from under
it. The chain is only a narrow strip, and covers 12% of Earth. So you need more orbit planes, turned
against each other like the slices of an orange.

Try it. Start with one satellite, the picture that you know from lesson 2:

{{ sim: constellation }}

**What to look for.** Press *One full plane* and look at the last number: in Kyiv the longest gap is still
about 17 hours, although 22 satellites are flying. Now pull *Orbit planes* slowly to the right and watch
the blue of the map disappear. At 4 planes the longest gap in Kyiv is down to a minute, and from 8 planes
on there is none.

Then choose **Quito** as the observer, and go back to 8 planes. On the equator the same constellation leaves
gaps of an hour and a half, and only about 20 planes close them. Why does Kyiv need so few? It is the top
of the wave from lesson 2. With an inclination of 53° all satellites turn back just north of Kyiv, and
there they crowd together. Over the equator they are spread out thinly.

Three more things to try:

- **Starlink, first shell.** A **shell** is a group of planes with the same altitude and inclination. Here
  72 planes with 22 satellites make 1,584. This was the first part of Starlink, complete in 2021
  (source: [NASASpaceflight](https://www.nasaspaceflight.com/2021/05/starlink-complete-first-shell/)).
  From Kyiv you see 17 to 21 of them at any moment. Yet 13% of Earth has nothing: with an inclination of
  53° nobody beyond 61° north is ever reached. For the far north Starlink has other satellites, closer
  to the poles.
- **GPS.** 24 satellites in 6 planes. Nearly every place on Earth sees at least four
  (source: [GPS.gov](https://www.gps.gov/space-segment)), and in our model Kyiv sees 7 to 9.
- **Three geostationary.** The whole of Clarke's idea: three satellites, and only the far north and south
  are left out.

So about 440 satellites at 550 km (20 planes of 22) are enough to close the gaps. Why did Starlink launch
1,584, and why are more than 11,000 working as of January 2027
(source: [Jonathan McDowell](https://planet4589.org/space/con/star/stats.html))? Because being in view is
only half of the job. One satellite can carry only so much data, and everybody in its footprint shares it.
Twice as many satellites can serve twice as many people. And with many in view, one of them is surely not
behind a tree.

(These are the numbers of our model, with perfectly even planes. The real ones are a little uneven, and as
you read in lesson 1, Starlink is moving many satellites down to 480 km. Lower means even less delay, but
also smaller footprints.)

And low satellites do not last. They fall within several years, so a constellation in LEO is never
finished: somebody has to keep launching.

## 8. Which orbit for which job

| Orbit | Altitude | Good at | Price | Used for |
| --- | --- | --- | --- | --- |
| LEO | up to 2,000 km | detail, strong signal, short delay | small footprint, short passes, drag | ISS, internet, science |
| SSO, a part of LEO | 500 to 900 km | the same light every day, the whole Earth | as LEO | pictures of Earth, weather |
| MEO | 2,000 to 35,786 km | large footprint with few satellites | radiation | navigation |
| GEO | 35,786 km | stands still, 42% of Earth | long delay, weak signal, nothing for the far north | TV, weather, ships |
| HEO | from several hundred to 40,000 km | hours above the far north | moves, long delay | communication in the Arctic |

There is no best orbit. There is a job, and the orbit whose price you can live with.

## 9. The formulas

**The share of Earth.** From lesson 2 you have the angle θ, the radius of the footprint. The circle with
this radius on a ball covers

**share = (1 − cos θ) / 2**

For Starlink down to the horizon: cos θ = 6,378 / 6,928 = 0.921, so the share is 0.079 / 2 = 4%. However
high you go, cos θ never falls to 0, so the share never reaches one half.

**The delay.** With the distance **d** to the satellite and the speed of light **c**:

**delay = 2d / c**

Straight below the satellite d is the altitude. At the edge of the footprint it is longer: for GEO
41,679 km, which makes 278 ms instead of 239.

**The altitude of GEO.** In lesson 1 we had T = 2π √(r³ / μ). Now we know the period and want the distance,
so we turn the formula around:

**r = ∛(μ × (T / 2π)²)**

With T = 86,164 s this gives r = 42,164 km from the centre of Earth. Take away 6,378 km, and you have
35,786 km. The number that everybody in the satellite business knows by heart is nothing but the length of
a day.

**How high the dish points.** For a satellite straight south (or north) of you, with your latitude φ
("phi"):

**tan(elevation) = (cos φ − R / r) / sin φ**

For Kyiv: (0.637 − 0.151) / 0.771 = 0.630, and that is the tangent of 32.2°.

**Satellites in one plane.** Each footprint covers 2θ of the circle, so you need at least 180° / θ of them,
rounded up. For 550 km and 25°: 180 / 8.45 = 21.3, so 22.

Here are all of them in Python, for four altitudes:

```python
from math import acos, ceil, cos, pi, radians

EARTH_RADIUS, MU, LIGHT = 6378.137, 398600.4418, 299792.458

def one_satellite(altitude, min_elevation):  # km, degrees
    low = radians(min_elevation)
    far = EARTH_RADIUS + altitude
    radius = acos(EARTH_RADIUS * cos(low) / far) - low
    share = 100 * (1 - cos(radius)) / 2      # %
    delay = 1000 * 2 * altitude / LIGHT      # ms, straight below
    per_plane = ceil(pi / radius)            # satellites
    return share, delay, per_plane

day = 86164.1                                # s
geo = (MU * (day / (2 * pi)) ** 2) ** (1 / 3) - EARTH_RADIUS

for km in (550, 2000, 20200, geo):
    share, delay, plane = one_satellite(km, 25)
    print(f"{km:6.0f} km: {share:4.1f}% {delay:6.1f} ms {plane:3}")

#    550 km:  0.5%    3.7 ms  22
#   2000 km:  3.4%   13.3 ms   9
#  20200 km: 19.5%  134.8 ms   4
#  35786 km: 22.9%  238.7 ms   4
```

**What this model leaves out.** The circles are perfect, the planes stand still, and the satellites are spread
evenly. We also counted only the way through space: on a real connection the signal also travels through
cables and computers on the ground, which adds more. And "in view" does not yet mean "works": whether the
signal is strong enough is the subject of lesson 6.

## Glossary

Latency
:   The delay between sending and receiving. Via a geostationary satellite at least 239 ms one way.

SSO, sun-synchronous orbit
:   A low orbit whose plane turns by about 1° a day, together with the direction to the Sun. The satellite
    crosses each latitude at the same local time on every lap.

MEO, medium Earth orbit
:   Everything between LEO and GEO.

GNSS, global navigation satellite system
:   Satellites that tell a receiver where it is: GPS, Galileo and others.

Van Allen belts
:   Two rings around Earth in which its magnetic field holds fast particles. They damage electronics.

HEO, highly elliptical orbit
:   A very stretched orbit. The satellite stays for hours around its high apogee.

Molniya orbit
:   An HEO tilted by 63.4°, with a lap of 12 hours and its apogee above the north.

Constellation
:   A group of satellites that works together as one service.

Shell
:   The planes of a constellation that share the same altitude and inclination.

## Check yourself

<details markdown="1">
<summary>A company offers "a satellite that hovers over Berlin all day". What do you tell them?</summary>

It is impossible. Every orbit goes around the centre of Earth, so a satellite can stand still only above the
equator. They can have a geostationary satellite low in the south, about 30° above the horizon. Or
a constellation in which there is always another satellite high above Berlin.
</details>

<details markdown="1">
<summary>A video call goes through a geostationary satellite. Can a better transmitter remove the delay?</summary>

No. A stronger signal is easier to receive, but not faster. The delay comes from the distance and the speed
of light: 2 × 35,786 km takes 239 ms. Only a lower orbit helps, and then you need many satellites.
</details>

<details markdown="1">
<summary>You have a full plane of 22 satellites at 550 km, and 22 more to launch. Do you add them to the same plane or to a second one?</summary>

To a second one, if you want to cover more of Earth. The chain of the first plane is already closed, so more
satellites there only give its strip a second satellite in view. A second plane adds a new strip: the
covered share grows from 12% to 23%, and the longest gap in Kyiv falls from 17 hours to 5.
</details>
