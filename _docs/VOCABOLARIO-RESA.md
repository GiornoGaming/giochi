# Vocabolario di resa

Lessico da usare **sempre** nelle revisioni, negli elenchi dei difetti e nei registri dei giri (regola 15). Il **brief iniziale di una scena** descrive invece il luogo fisico, senza numeri di luce né tecnica: vedi `metodo/08_scena_resa.md`. Perché: una richiesta scritta con il termine esatto dà un risultato diverso da una generica. Fonte di partenza: elenco di ziwenxu_ del 2026-12-13 (`ricerca/2026-12-13_vocabolario-resa-e-repo.md`), ordinato qui per passaggio della nostra pipeline. Tra parentesi il parallelo VFX dove aiuta.

## Come si usa
- Ogni brief di luce, materiale o scena nomina i termini che gli servono, non "luce bella" o "più realistico".
- In revisione si controlla per voci: cosa manca tra bevel, usura, contact shadows, foschia, grana?
- Non si incolla l'elenco intero in un prompt: si scelgono le voci del passaggio in corso.

## Concept (passo 1)
Composition, leading lines, value hierarchy, color scripting, silhouette readability, scale reference, environmental storytelling, motivated lighting, practical lights, time of day.

## Modello e UV (passi 2–5)
- Forma: bevel / chamfer edges, weighted normals, smoothing groups, silhouette detail, kitbashing, modular assets.
- Peso: LOD, HLOD, Nanite (geometria virtuale: niente LOD a mano), instancing, impostors, mesh simplification.
- UV e texture: texel density, tileable textures, trim sheets, texture atlases, triplanar mapping, anti-tiling / stochastic texturing, mipmapping, virtual texturing.

## Materiali (passi 6–7)
- Base PBR: albedo / base color, metallic / roughness, normal map, detail normal, height map, GGX.
- Rilievo: parallax occlusion mapping, displacement, tessellation.
- Strati: layered materials, material blending, vertex color blending, height-based blending, decals, mesh decals.
- Invecchiamento: wear and tear / edge wear, weathering, grime / dirt masks, curvature maps, wetness, moss / age layers.
- Speciali: clear coat, anisotropy, sheen (tessuti), subsurface scattering, translucency, transmission, thin-film.

## Luce (in Unreal)
- Sorgenti: directional, point / spot / rect / area, emissive, IES profiles, light functions / gobos, sky light, HDRI / image-based lighting, physical sun and sky.
- Unità: lux, lumen, candela, temperatura in Kelvin, EV100.
- Indiretta: global illumination (Lumen = GI ibrida in tempo reale), multi-bounce, color bleeding, light probes, lightmaps (GI precalcolata, come un bake), light leaking.
- Impostazione: three-point, rim light, fill / bounce card, light portals.
- Ombre: virtual shadow maps, contact shadows, soft shadows (PCSS), distance field shadows, ray-traced shadows, shadow bias.
- Occlusione: ambient occlusion (SSAO, GTAO, RTAO), specular occlusion, micro-shadowing, bent normals.
- Riflessi: screen-space reflections, reflection captures / probes, planar reflections, ray-traced reflections, fresnel.
- Ray e path tracing: hardware ray tracing, path tracing (riferimento "da Arnold" dentro Unreal), denoising.

## Atmosfera
Exponential height fog, volumetric fog, god rays / light shafts, dust / haze, volumetric clouds, sky atmosphere, aerial perspective, rain / snow particles, wind, wet surfaces.

## Camera e post
Physical camera (aperture, shutter, ISO), cine camera, focal length / sensor size, exposure (manuale o auto), local exposure, white balance, tone mapping (ACES, AgX, filmic), color grading, LUT, bloom, lens flare, depth of field / bokeh, motion blur, chromatic aberration, vignette, film grain, sharpening. Anti-aliasing e upscaling: TAA, TSR, DLSS.

## Scena e mondo (level design)
Set dressing, clutter / props, modular kit, PCG (scattering procedurale), level instances, data layers, world partition / streaming, splines, landscape layers, terrain blending, foliage (wind, translucency, instancing).

## Animazione e personaggi
Skeletal animation, control rig, IK / full-body IK, foot placement, blend spaces, state machines, root motion, motion matching, motion warping, retargeting, additive animation, ragdoll / physical animation, cloth, groom, blend shapes, secondary motion.

## VFX e fisica
Niagara, GPU particles, flipbook, soft particles, fluid / smoke / fire, destruction / fracture, rigid body, debris, impact effects.

## Game feel
Hit stop, screen shake, camera lag / smoothing, look-ahead, coyote time, input buffering, animation canceling, easing curves, squash and stretch, anticipation, follow-through, haptics.

## Audio
Spatial audio, occlusion / obstruction, reverb zones, convolution reverb, adaptive music, dynamic mixing, footstep surface detection, ambient soundscapes.

## Prestazioni
Frame budget, GPU profiling, draw calls, overdraw, shader / PSO caching, streaming, culling (frustum, occlusion, distance), dynamic resolution.
