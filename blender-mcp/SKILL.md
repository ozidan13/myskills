---
name: blender-mcp
description: Control Blender 3D through the MCP for Blender server (ahujasid/mcp-for-blender) to build procedural scenes, meshes, materials, lighting, rigging, retopology, and camera animations. Use whenever working with Blender MCP tools (`execute_blender_code`, viewport screenshots, Poly Haven / Sketchfab / Hunyuan3D / Hyper3D integrations) or installing/updating the Blender addon. Pair with `/blender-assembly` before writing bpy geometry code.
---

# MCP for Blender (`mcp-for-blender`)

Drive **Blender 3D** directly from AI agents via the Model Context Protocol (`ahujasid/mcp-for-blender`).

## Setup & Addon Installation

1. **MCP Server Config**: Uses `mcp-for-blender` (`uvx mcp-for-blender` or local `python -m blender_mcp.server`) configured globally in Antigravity, OpenCode, Claude Code, Cursor, Codex, and Windsurf.
2. **Blender Addon**: Bundled inside `<skill-dir>/bundled/addon.py`. Install into Blender:
   - Run `uvx mcp-for-blender install-addon` (or in Blender: **Edit → Preferences → Add-ons → Install from Disk...** and select `bundled/addon.py`), then enable **Interface: MCP for Blender**.
   - Press `N` in Blender's 3D Viewport → open the **MCP for Blender** panel → click **Start MCP Server** (`localhost:9876`).

## Official Domain Guides (`guides/`)

Always read the relevant official guide inside `<skill-dir>/guides/` before scripting complex Blender operations:
- `guides/scene.md` — Scene layout, camera framing, lighting, world HDRIs
- `guides/bpy.md` — Safe `bpy` API idioms and Blender 4.x/5.x compatibility
- `guides/materials.md` — Principled BSDF, procedural shaders, texture nodes
- `guides/animation.md` — Keyframes, F-curves, camera paths, Graph Editor
- `guides/rigging.md` — Armatures, bone constraints, weight painting
- `guides/retopology.md` — Remeshing, decimation, clean edge flow
- `guides/level-design.md` — Modular environments and scale standards

## Workflow Discipline
1. Always inspect the existing scene first (`get_scene_info` + `get_viewport_screenshot`).
2. Before writing procedural geometry scripts (`execute_blender_code`), pair with **`/blender-assembly`** rules (`size=2` cubes, `bmesh` directional beams, immediate `transform_apply`, `verify_bounds`).
3. Verify visually after major changes via viewport screenshot and iterate cleanly.
