# Flannan Isles: 10-second test, Path A (Higgsfield)

## Plan and cost (quoted from the connected Higgsfield account)
| Step | Model | Count | Credits |
|---|---|---|---|
| Moore character sheet | Nano Banana 2, 9:16, 2k | 1 | 2 |
| Keyframes, one per shot | Nano Banana 2 with the sheet as reference | 5 | 10 |
| Animate each keyframe | Seedance 2.5, 4 s, 720p, no audio | 3 (shots 1, 2+5 from one clip, 3+4 from one clip) | 84 |
| Voiceover | ElevenLabs via Text to Speech V2 | 1–2 takes | ~1.5 |
| **Total** | | | **~100 credits at 720p** (~180 at 1080p) |

Leave ~40 extra credits for one re-roll.

## Locked style (prepend to every image prompt)
```
Vertical 9:16 hand-inked 2D cartoon cel. Thin tapered sepia-black dip-pen linework, never thick outlines.
Flat salmon-pink skin with red blush patches, oversized heads with small features crowded to the centre,
fine texture marks: stubble dots, wrinkles that follow the skull, wool dash rows, stone courses with cracks.
Palette locked to cobalt blue shadows, salmon light, cream and lilac pales, one lamp-yellow accent.
Low winter sun: hard diagonal split between warm light and cobalt shadow. Soft painterly background with
shallow depth of field. No 3D, no photo, no text.
```

## Cast
**Joseph Moore, relief keeper (1900).** Tall and narrow, with a very long drooping nose that enters the frame first. Stacked bags under hooded eyes with lilac whites, heavy lash line, bushy barbed black brows, stubble dots, black sideburns. Yellow oilskin sou'wester hat with a wide brim, dark cobalt oilskin coat with cream buttons.

**Crewman of the Hesperus (extra).** Short and very wide, with a square head, flat cobalt cap and a cobalt knit sweater. Squinting grin with a single gold tooth.

Character sheet prompt:
```
[STYLE] Character turnaround sheet of Joseph Moore: front, three-quarter, profile, plus five expression heads
(neutral, blink, worried, suspicious, shock with huge lilac disc eyes and pinprick pupils and open jaw showing
both rows of teeth). Plain lilac background.
```

## Shots (image prompt, then motion prompt)
1. **0.0–2.1 s: "The whistle blows. Then a rocket."**
   Image: `[STYLE] Deck of a small steamship in a rough grey-blue sea. Short wide crewman with a gold tooth raises a flare pistol. Behind, a steep island with a short white lighthouse and an empty flagpole. Steam bursts from a cobalt funnel with a yellow band.`
   Motion: `Steam bursts from the funnel, the crewman fires; a salmon-glowing flare arcs over the island and bursts. Slow push-in. Waves move.`
2. **2.1–4.4 s: "Nobody answers. December 1900. Flannan Isles."**
   Image: `[STYLE] Close-up of Moore on deck, eyes turned toward the blurred island behind him, brows rising into worry.`
   Motion: `He blinks, his brows lift, then his eyes narrow with suspicion. Gentle drift. Background stays soft.`
3. **4.4–6.5 s: "The relief boat finds the lighthouse silent. Gate shut."**
   Image: `[STYLE] Low angle up a white lighthouse tower with a dark, unlit lantern room. A stone wall with a shut iron gate at the bottom. Gulls.`
   Motion: `Camera tilts down from the dark lantern to the gate. Moore's large hand enters from the right and pushes the gate; it creaks a little.`
4. **6.5–8.8 s: "Beds empty. Two oilskin coats missing."**
   Image: `[STYLE] Cool cobalt keepers' room, a window throwing a warm salmon patch across the floor. Two empty wooden box beds, blankets thrown back. A peg rail with one yellow oilskin coat and two empty pegs.`
   Motion: `Slow pan from the empty beds to the peg rail, push in on the two empty pegs. Dust drifts in the light.`
5. **8.8–10.0 s: "And three keepers… gone."**
   Image: `[STYLE] Close-up of Moore in shock: huge lilac disc eyes, pinprick pupils, jaw dropped showing teeth, hands thrown up, a brass lantern falling from his grip. Blurred room behind.`
   Motion: `Head snaps back, hands fly up, lantern falls out of frame. Quick punch-in on his eyes.`

## Voiceover (ElevenLabs)
Calm, low, weathered narrator. Slight pause before "gone."
```
The whistle blows. Then a rocket. Nobody answers. December 1900. Flannan Isles.
The relief boat finds the lighthouse silent. Gate shut. Beds empty. Two oilskin coats missing.
And three keepers... gone.
```
Suggested preset voices on the connected account: Alistair, Harrison, Gideon (try 2, keep 1).
