---
title: Ground track and passes overhead
lede: Which places does a satellite fly over, and when does it cross your sky?
short: Ground track and passes
---

In lesson 1 we looked at an orbit from far away, with Earth as a ball in the middle. Now we come
down to the ground and ask what the same orbit looks like to somebody who lives there.

After this lesson you will be able to explain why a satellite comes back over a different place on
every lap, why its path looks like a wave on a map, why the International Space Station (ISS) never
flies over Oslo, why it crosses your sky in eleven minutes at most, and how to read the little round
chart that tells you where in the sky to look.

## 1. The orbit stays, Earth turns

The ISS flies straight over Kyiv. One lap takes 93 minutes, so 93 minutes later the station is back
at the same point of its orbit. Is it over Kyiv again?

No. It is over western Germany. The station did nothing unusual: it flew the same circle as before.
It was Kyiv that moved.

Imagine a globe on a stand and a large hoop held around it at a slant. The hoop is the orbit. Now
turn the globe. The hoop does not turn with it, because nothing connects the two.

A real orbit has no hands to hold it, so why doesn't it swing around? Imagine a flat sheet of glass
that fills the hoop and cuts right through the globe. The whole orbit lies in this sheet, which is
called the **orbit plane**. Gravity pulls the satellite towards the centre of Earth, and the centre
lies in the sheet too. So the pull always runs along the glass and never sideways out of it. Nothing
pushes the satellite off the sheet, and the sheet keeps its direction among the stars while Earth
turns inside it.

(Almost. Earth is slightly thicker around the middle, and this turns the plane of the ISS by about
5° a day. Lesson 4 shows how. Here we leave it out.)

{{ figure: orbit-stays-earth-turns | The same orbit, 93 minutes apart. The satellite is back at the same point, but Kyiv has moved on to the east. }}

How far does Kyiv get? To answer that we need a way to name places. Two numbers are enough:

- **Latitude** says how far north or south you are. It is 0° on the **equator**, the circle around
  the middle of Earth, and 90° at the North and South Poles. It is an angle at the centre of Earth:
  draw one line from the centre to you and another to the nearest point of the equator, and the
  latitude is the angle between them. So it is also your distance from the equator, and each degree
  is about 111 km on the ground.
- **Longitude** says how far east or west you are, from 0° to 180° each way. It is counted from a
  line between the poles that passes through Greenwich, in London.

Kyiv is at 50.45° north, 30.52° east. That puts it 50.45 × 111 ≈ 5,600 km from the equator. One degree
of longitude is about 111 km too, but only on the equator: towards the poles the lines come together.

Now the calculation:

1. Earth turns 360° in 24 hours, always to the east. That is 15° per hour.
2. One lap of the ISS is 93 minutes, or 1.55 hours.
3. In that time Earth turns 15 × 1.55 ≈ 23°.

So the ground moves 23° east during every lap. For us, who move with the ground, it looks the other
way round: **every lap comes back 23° farther west.** (More exactly 23.3°. Earth turns once in a
sidereal day, which is 4 minutes shorter than 24 hours.)

Suppose the ISS crosses the equator, going north, at 30° east. One lap later it crosses at 6.7°
east, then at 16.6° west, then at 39.9° west. Each step is 2,594 km along the equator. After 15 to
16 laps the steps add up to a full 360°, and a day has passed.

The point on the ground straight below a satellite is the **subsatellite point**. As the satellite
flies, this point draws a line across the land and the sea: the **ground track**.

## 2. Why the track is a wave

If you have ever seen the ISS on a map, you have seen its ground track: a wave that swings north and
south around the world. Does the station fly like a snake?

No, it flies in a plain circle. The wave comes from the map. You can make one at home: wrap a sheet
of paper around a candle, cut through both at a slant, and unroll the paper. The cut was straight,
but the edge of the paper is now a wave.

A map does the same thing. It is the surface of a ball, unrolled. A circle that runs around the ball
at a slant becomes a wave:

{{ figure: tilted-circle-unrolled | A tilted circle on the globe, and the same circle on a flat map. The four numbered points are the same in both. (Here Earth stands still, so the wave ends where it began.) }}

How high the wave swings depends only on the tilt. The angle between the orbit plane and the plane of
the equator is called the **inclination**. The ISS has an inclination of 51.6°, so its track reaches
51.6° north and 51.6° south, and no farther. **The inclination is the highest latitude that the
satellite flies over.**

That decides who gets a visit. London (51.5°) and Kyiv (50.45°) are just inside. Oslo (59.9°) is
not: the ISS never flies over it.

Some inclinations to remember:

| Inclination | The satellite flies |
| --- | --- |
| 0° | along the equator, to the east |
| 51.6° | between 51.6° north and 51.6° south, like the ISS |
| 90° | over both poles, so in the end over every place on Earth |
| more than 90° | westward, against the turn of Earth |

The last row needs a word. At 97.8° the hoop is tilted past the poles, so the satellite leans back
towards the west. Its highest latitude is then 180 − 97.8 = 82.2°. Many satellites that photograph
Earth fly like this, and lesson 3 explains why.

The next simulator puts it all together. The green circle in it is the **footprint**: the part of
Earth that has the satellite above its horizon at this moment. It gets its own section below, together with
the *Minimum elevation* slider, so leave that slider at 0° for now.

{{ sim: globe-and-map }}

**What to look for.** On the globe the white orbit stands still, and the ground slides east under it.
On the map the same motion looks like a wave that moves west: the arrow on the equator shows the step,
23.3° per lap.

Four things to try:

- **Turn the camera with Earth.** Now the ground stands still and the orbit creeps west. This is how
  it looks to us, and both views are right.
- **A whole day.** Set *Laps shown* to 16. The tracks cover everything between 51.6° north and south
  like a net, and they are densest near its northern and southern edges.
- **Near-polar.** The net now covers almost the whole world.
- **Equatorial.** No tilt, no wave: the track is a straight line.

Why is the net densest at the edges? Look at the wave: it crosses the equator steeply, but at the top
it runs almost level before it turns back. So the satellite stays near its highest latitude for a
long time. The ISS spends 14% of its time in the strip between 45° north and 51.6° north. A strip of
the same width along the equator gets only 5%. Kyiv lies in the first strip, and section 5 shows what
it gains from that.

## 3. The launch site has a say

If you could choose freely, you would give each satellite exactly the inclination it needs. But a
rocket starts from the ground, and the ground sets a limit.

As soon as the engine is off, the satellite is in an orbit plane. That plane must pass through the
centre of Earth, as every orbit plane does, and also, roughly, above the place it was launched from.
Look at Earth from the side:

{{ figure: launch-latitude | Two orbit planes seen edge-on. A plane tilted by less than 28.5° never passes above a launch site at 28.5° north. }}

A plane with a small tilt stays close to the equator and never passes above the launch site. So
**a rocket cannot go straight into an orbit whose inclination is lower than the latitude of its launch
site.** Higher is possible: the rocket only has to head more to the north or to the south.

- **Cape Canaveral** in Florida, USA, is at 28.5° north. Straight east from there gives 28.5°.
- **Kourou** in French Guiana, the launch site of Europe, is at 5° north
  (source: [ESA](https://www.esa.int/Enabling_Support/Space_Transportation/Europe_s_Spaceport/Europe_s_Spaceport2),
  the European Space Agency). It is well placed for orbits above the equator.
- **Baikonur** in Kazakhstan is at 46° north. Straight east from there a rocket would fly over China,
  so Russian rockets head a little more to the north, and that gives 51.6°
  (source: [Wikipedia](https://en.wikipedia.org/wiki/Baikonur_Cosmodrome)).

This is where the inclination of the ISS comes from. It was
[chosen](https://earthobservatory.nasa.gov/features/OrbitsCatalog/page3.php) so that rockets from both
Baikonur and Florida could reach it.

Couldn't the satellite tilt its plane later, with a burn? It can, but the price is terrible. The burn
has to turn the whole speed of 7.66 km/s to a new direction. Going from 28.5° to 0° at the altitude
of the ISS takes a burn of 3.8 km/s, half of the speed that the rocket has just worked so hard to
give.

Launching east has one more advantage. The ground itself moves east, at 465 m/s on the equator and at
409 m/s in Florida, and the rocket gets this speed for free.

## 4. The footprint: who can see the satellite

The ISS never flies over Oslo. Still, people in Oslo see it. A satellite does not have to be straight
above you, only above your horizon. So how far away can it be?

Stand on a beach, and the sea ends about 5 km away. That line is the **horizon**: behind it the ground
curves down, out of sight. Climb a tower of 300 m, and the horizon moves out to 62 km. From the ISS
it is 2,254 km away.

It works both ways: if the station can see you, you can see the station. So around the subsatellite
point there is a circle 2,254 km in radius, and everybody inside it has the ISS above their horizon.
This circle is the footprint. When the ISS is above Kyiv, its footprint reaches Oslo, Rome and even
London, 2,136 km away. Madrid is outside.

But "above the horizon" can mean very little. To say how high a satellite is in the sky, and in which
direction, we need two more angles:

- **Elevation** is how far up you have to look: 0° is the horizon and 90° is straight up. The point
  straight up is called the **zenith**. Your fist at the end of your outstretched arm covers about 10°.
- **Azimuth** is the direction along the horizon, counted clockwise from north, as on a compass: north
  is 0°, east 90°, south 180°, west 270°.

{{ figure: azimuth-and-elevation | Two angles are enough to point at anything in the sky. }}

When the ISS is above Kyiv, its elevation in London is 1°. The first house hides it. Radio has the same
trouble with houses, trees and hills, and close to the horizon the signal also has to cross much more
air. So people who work with satellites choose a **minimum elevation**, often 5° or 10°, and ignore
everything lower. The useful footprint is then smaller.

{{ sim: footprint }}

**What to look for.** Keep the ISS and raise the minimum elevation from 0° to 10°. Those ten degrees,
one fist above the horizon, cost more than half of the footprint: its radius shrinks from 2,254 to
1,390 km, and its area by 62%. Then do the same with the geostationary satellite. From so high up it
loses only 20%.

Altitude is what makes a footprint large:

| Satellite | Altitude | Footprint, across | Share of Earth |
| --- | --- | --- | --- |
| ISS | 420 km | 4,507 km | 3% |
| Starlink | 550 km | 5,117 km | 4% |
| GPS | 20,200 km | 16,946 km | 38% |
| a geostationary TV satellite | 35,786 km | 18,100 km | 42% |

No satellite ever sees half of Earth, however high it flies. The horizon is always in the way.

You can now go back to the first simulator and try its *Minimum elevation* slider too.

## 5. A pass lasts minutes

The footprint moves with the satellite. When its front edge reaches you, the satellite **rises** above
your horizon. When its back edge leaves you, the satellite **sets**. The time in between is a
**pass**.

How long does it last? The ISS flies at 7.66 km/s on its large circle, and the subsatellite point runs
along the smaller circle on the ground, at 7.18 km/s. The footprint is 4,507 km across:

4,507 ÷ 7.18 ≈ 628 s ≈ **10.5 minutes**

This is the longest possible pass, when the middle of the footprint goes over you. (Earth turns while
the satellite flies, partly in the same direction, so the real maximum is a little longer: 10.9
minutes.) If only the side of the footprint brushes over you, the pass is shorter. It is also lower:

{{ figure: pass-strips | You are in the middle, seen from above, and three tracks pass you. The satellite is above your horizon while its subsatellite point is inside the circle, 2,254 km in radius. }}

The picture also shows why a high pass is a treat. A track can cross the circle anywhere, but only the
tracks in the narrow shaded strip, closer to you than 630 km, climb above 30°. The strip takes up 630 of
2,254 km, or 28%. The other 72% of passes stay lower than 30°: three fists above the horizon.

That is what happens in Quito, on the equator: the ISS makes about four passes a day there, and 72%
of them stay below 30°. Kyiv is luckier. Remember the level top of the wave: the track turns back only
130 km north of Kyiv, so near the city it runs almost straight east, and one lap after another comes
close. Kyiv gets about six passes a day, and more than half of them climb above 30°. (Both counts
come from our simple model, over 60 days.)

Here is a day in Kyiv from the same model. The clock starts at the first rise:

| Rises after | Lasts | Highest elevation | From → to |
| --- | --- | --- | --- |
| 0 h 00 min | 8.9 min | 12° | south → east |
| 1 h 35 min | 10.7 min | 48° | south-west → east |
| 3 h 12 min | 10.9 min | 75° | west → east |
| 4 h 49 min | 10.9 min | 88° | west → east |
| 6 h 25 min | 10.4 min | 29° | west → south-east |
| 8 h 03 min | 6.9 min | 5° | west → south |
| 23 h 14 min | 6.5 min | 4° | south → east |

Two things stand out. The passes come about 97 minutes apart, although a lap takes 93. In 93 minutes
Kyiv has moved on to the east, and the satellite needs about 4 more minutes to catch up. And after six
passes there is a break of 15 hours. Each lap lies 23.3° farther west, so in the end the track leaves
Kyiv behind, and Earth has to carry the city around to the orbit again.

## 6. Reading the sky

You know that the ISS will rise in 5 minutes. Where do you look, and where will it go? A list of angles
is hard to imagine, so there is a picture for this: the **sky plot**.

Imagine the sky as a dome and flatten it into a disc. The edge of the disc is the horizon, all the way
around you. The middle is the zenith. A satellite that rises in the west and passes straight overhead
draws a line from the left edge, through the middle, to the right edge. A low pass only cuts off a
piece near the edge.

(One warning. Here east is on the right, as on a map, and this is usual in programs for satellites. Star
charts put east on the left, because you hold them over your head and look up at them. Check
where the E is before you go outside.)

{{ sim: pass-overhead }}

**What to look for.** The dots on the path are one minute apart. Near the horizon they crowd together,
and near the middle they are far apart: the satellite seems to crawl, races overhead, and crawls away
again. Its real speed never changes. It only comes closer, from 2,350 km away to 420 km, just as a
distant plane seems to hang in the air and a low one rushes past.

Then press *One lap later* several times. You walk through a day, 23.3° at a time: some passes, a few of
them high, and then many laps with nothing at all.

- **Move the track** slowly away from 0° with Quito as the observer. After only 7° the highest
  elevation has fallen from 90° to 30°. This is the narrow strip from section 5.
- **Raise the altitude** to 2,000 km. The footprint grows, and the longest passes last 30 minutes.
- **Choose Reykjavik.** At 64° north the ISS never flies over it, but the footprint still reaches it.
  All passes stay low in the south.

To see the real station, use the app of NASA, the US space agency. It is called
[Spot the Station](https://www.nasa.gov/humans-in-space/spot-the-station-frequently-asked-questions/)
(as of December 2026), and it tells you what this lesson has explained: when a pass begins, how long
it lasts, the highest elevation, and the directions of rise and set. It does not list six passes a
day, though, but from one a month to several a week, because your eyes need more than elevation. The
station shines only because the Sun lights it. So you see it around dawn and dusk, when your sky is
dark and the station, high above, is still in sunlight. A radio needs no sunlight and can use every
pass.

## 7. The formulas

**The shift per lap.** T is the period from lesson 1, and one turn of Earth takes 86,164 s:

**shift = 360° × T / 86,164 s**

For the ISS: 360 × 5,578 / 86,164 = 23.3°.

**The latitude.** Let **i** be the inclination, and let **u** be the angle that the satellite has flown
since it crossed the equator on its way north: 0° at the equator, 90° a quarter of a lap later. Then

**sin(latitude) = sin(i) × sin(u)**

This is the wave. At u = 90° the last part is 1, so the latitude equals the inclination: the top of the
wave.

**The footprint.** At its edge the line of sight just touches the ground. There it makes a right angle
with the radius of Earth, so we have a right triangle:

{{ figure: footprint-triangle | The angle θ at the centre of Earth is the radius of the footprint. (The altitude is drawn much too large.) }}

With R for the radius of Earth and h for the altitude:

**cos θ = R / (R + h)**

For the ISS: 6,378 / 6,798 = 0.938, so θ = 20.2°. At 111 km per degree that is about 2,250 km. With a
minimum elevation **ε** ("epsilon") the triangle has no right angle any more, and the formula becomes
θ = arccos(R × cos ε / (R + h)) − ε.

Latitude is an angle at the centre of Earth too, so the two can be added. At the top of its wave the
ISS is above 51.6° north, and its footprint reaches 51.6 + 20.2 = 71.8° north. Farther north nobody
ever has it above the horizon.

The ground track in Python. The new part is `east`: how far around the globe the satellite has got,
before we take away the turn of Earth.

```python
from math import asin, atan2, cos, degrees, pi, radians, sin, sqrt

MU, EARTH_RADIUS, SIDEREAL_DAY = 398600.4418, 6378.137, 86164.1

def ground_track(altitude, inclination, minutes):  # km, degrees, min
    radius = EARTH_RADIUS + altitude
    period = 2 * pi * sqrt(radius ** 3 / MU)       # s, from lesson 1
    flown = 2 * pi * minutes * 60 / period         # the angle u
    tilt = radians(inclination)
    lat = degrees(asin(sin(tilt) * sin(flown)))
    east = degrees(atan2(cos(tilt) * sin(flown), cos(flown)))
    turned = 360 * minutes * 60 / SIDEREAL_DAY     # the turn of Earth
    lon = (east - turned + 180) % 360 - 180        # from -180° to 180°
    return lat, lon

for minutes in (0, 10, 20, 30, 93):
    lat, lon = ground_track(420, 51.6, minutes)
    print(f"{minutes:3} min: {lat:6.1f} {lon:7.1f}")

#   0 min:    0.0     0.0
#  10 min:   29.4    24.0
#  20 min:   49.9    65.3
#  30 min:   44.7   120.8
#  93 min:    0.1   -23.2
```

After one lap the satellite is on the equator again, about 23° farther west.

**What this model leaves out.** Earth is a perfect ball, the orbit is a circle, there is no drag, and
the orbit plane stands still. That is enough to see where a satellite goes and how long you can see it.
It is not enough to say when: after a day the real ISS is minutes away from where this model puts it.
Lesson 4 shows how real predictions are made.

## Glossary

Orbit plane
:   The flat sheet in which the whole orbit lies. It always passes through the centre of Earth.

Equator
:   The circle around the middle of Earth, halfway between the poles.

Latitude
:   How far north or south a place is, as an angle at the centre of Earth: 0° on the equator, 90° at
    the poles. Each degree is about 111 km.

Longitude
:   How far east or west a place is, from the line through Greenwich: up to 180° each way.

Subsatellite point
:   The point on the ground straight below a satellite.

Ground track
:   The line that the subsatellite point draws on Earth.

Inclination
:   The angle between the orbit plane and the plane of the equator. It is also the highest latitude that
    the satellite flies over (above 90°, take 180° minus the inclination).

Horizon
:   The line where the ground curves down out of sight.

Footprint
:   The part of Earth that has the satellite above its horizon, or above a chosen minimum elevation.

Elevation
:   How high something is in the sky: 0° on the horizon, 90° straight up.

Zenith
:   The point of the sky straight above you.

Azimuth
:   The direction along the horizon, clockwise from north: east is 90°, south 180°, west 270°.

Minimum elevation
:   The lowest elevation at which a satellite is still useful, often 5° or 10°.

Pass
:   The time from the moment when a satellite rises above your horizon to the moment when it sets.

Sky plot
:   The sky drawn as a disc: the edge is the horizon, the middle is the zenith.

## Check yourself

<details markdown="1">
<summary>The ISS has just flown straight over Kyiv. Where is it 93 minutes later, and can Kyiv see it?</summary>

At the same point of its orbit, but above a place 23.3° farther west, in western Germany. That is about
1,650 km from Kyiv, inside the footprint of 2,254 km. So yes: it is low in the west, about 6° above the
horizon, and still coming closer. The next pass has just begun.
</details>

<details markdown="1">
<summary>On a map you see the track of an unknown satellite. It never goes beyond 28.5° north or south, and each lap lies 24° west of the last. What can you tell?</summary>

Its inclination is 28.5°, so it may have been launched straight east from Florida. Earth turns 15°
per hour, so 24° takes 1.6 hours: one lap is about 96 minutes. From lesson 1 you know that this means
an altitude of about 550 km.
</details>

<details markdown="1">
<summary>An app announces a pass: rise at azimuth 200°, set at azimuth 80°, highest elevation 12°. Where do you look, and is it worth going out?</summary>

It rises in the south, a little to the west, moves to the left through the south-east and sets in the
east. At its highest it is only one fist above the horizon, so you need an open view to the south-east.
Among houses it is better to wait for a higher pass: with the ISS, one lap later, about 97 minutes, may
already be better.
</details>
