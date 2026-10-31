# Scene sources

This small Work integration reuses the Viewer, lighting, and input modules from
https://github.com/zenitlab/smartPark-3D at 46d2ff03fa0118fc7d61173b913a2e4f580b5083 (MIT).
The upstream license is in vendor/smartpark/LICENSE. Changes cap pixel ratio, dispose
the animation loop, and replace external sky textures with a plain background.

Models and their colormap are from Kenney's Starter-Kit-City-Builder at
4535092b740b378b700efd9df9e27a631815b84a. The author explicitly licenses the included
3D assets under CC0. See public/models/SOURCE.md and LICENSE.md.

No building, character, vehicle, video or sky asset with unresolved provenance from
smartPark-3D is included. Work's main.js places the licensed models and binds native
device status to labels. It is a demonstration layout, not a measured site survey.

sources.json records the delivered file hashes and upstream URLs; the two modified
viewer files are marked modified and contain the local changes noted above.
