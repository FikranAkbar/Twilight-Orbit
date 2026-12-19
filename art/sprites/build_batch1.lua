-- build_batch1.lua — Dungeon Orbit Art Drop Batch 1: Core Sprites
-- Sources: art/sprites/<name>.aseprite
-- Export:  aseprite -b art/sprites/<name>.aseprite --sheet assets/sprites/<name>.png
-- Contract: GDD v0.3 §6 & HANDOFF_SPEC.md §3
--   16 px art grid, x3 display scale, <= 32 colours (32-colour master palette),
--   horizontal strip, crisp nearest-neighbor pixel art, no anti-aliasing.

local ROOT = "/Users/fikranakbar/Projects/games/dungeon-orbit/"
local OUT_DIR = ROOT .. "art/sprites/"

local function C(r, g, b, a)
  return Color(r, g, b, a or 255)
end

-- Master 32-colour palette (20 base colours from HANDOFF_SPEC §3 + 12 shading ramps)
local PAL = {
  C(27, 32, 39),    --  1 stone dark
  C(42, 50, 60),    --  2 stone mid
  C(58, 69, 82),    --  3 stone light
  C(40, 58, 38),    --  4 moss dark
  C(61, 90, 52),    --  5 moss light
  C(111, 227, 255), --  6 cyan
  C(183, 244, 255), --  7 cyan bright
  C(43, 127, 158),  --  8 cyan dim / teal mid
  C(139, 75, 216),  --  9 purple
  C(90, 47, 143),   -- 10 purple dark
  C(217, 58, 74),   -- 11 red
  C(143, 34, 48),   -- 12 red dark
  C(230, 224, 208), -- 13 bone
  C(179, 171, 152), -- 14 bone shade
  C(255, 209, 102), -- 15 gold
  C(184, 134, 47),  -- 16 gold dark
  C(110, 240, 176), -- 17 gem green bright
  C(87, 215, 107),  -- 18 hp / gem green mid
  C(242, 247, 252), -- 19 white
  C(7, 9, 12),      -- 20 ink black
  -- 12 ramp shades for crisp pixel art shading
  C(20, 59, 77),    -- 21 deep teal shadow
  C(31, 94, 117),   -- 22 teal dark
  C(74, 168, 184),  -- 23 teal highlight
  C(110, 71, 43),   -- 24 leather / wood mid
  C(69, 42, 26),    -- 25 leather / wood dark
  C(196, 123, 255), -- 26 purple bright (slime specular)
  C(59, 26, 94),    -- 27 purple deep (slime base)
  C(89, 32, 56),    -- 28 imp dark maroon-plum
  C(255, 123, 74),  -- 29 fiery orange
  C(122, 115, 101), -- 30 bone deep shadow
  C(38, 140, 88),   -- 31 gem emerald dark
  C(159, 182, 204), -- 32 steel silver
}

local KEY = {
  ["."] = C(0, 0, 0, 0),
  ["1"] = PAL[1],  ["2"] = PAL[2],  ["3"] = PAL[3],  ["4"] = PAL[4],  ["5"] = PAL[5],
  ["C"] = PAL[6],  ["c"] = PAL[7],  ["T"] = PAL[8],
  ["P"] = PAL[9],  ["v"] = PAL[10],
  ["R"] = PAL[11], ["r"] = PAL[12],
  ["e"] = PAL[13], ["E"] = PAL[14],
  ["g"] = PAL[15], ["G"] = PAL[16],
  ["x"] = PAL[17], ["X"] = PAL[18],
  ["W"] = PAL[19], ["K"] = PAL[20],
  ["D"] = PAL[21], ["d"] = PAL[22], ["t"] = PAL[23],
  ["b"] = PAL[24], ["B"] = PAL[25],
  ["p"] = PAL[26], ["V"] = PAL[27],
  ["m"] = PAL[28], ["o"] = PAL[29],
  ["s"] = PAL[30], ["z"] = PAL[31],
  ["S"] = PAL[32],
}

local function draw_grid(img, rows, ox, oy)
  ox = ox or 0
  oy = oy or 0
  for y, line in ipairs(rows) do
    for x = 1, #line do
      local ch = line:sub(x, x)
      local col = KEY[ch]
      if not col then
        error("Unknown pixel key '" .. ch .. "' at row " .. y .. " col " .. x)
      end
      if col.alpha > 0 then
        local px = x - 1 + ox
        local py = y - 1 + oy
        if px >= 0 and px < img.width and py >= 0 and py < img.height then
          img:putPixel(px, py, col)
        end
      end
    end
  end
end

local function assert_grid(name, f, rows, w, h)
  if #rows ~= h then
    error(string.format("%s frame %d: expected %d rows, got %d", name, f, h, #rows))
  end
  for y, line in ipairs(rows) do
    if #line ~= w then
      error(string.format("%s frame %d row %d: expected len %d, got %d", name, f, y, w, #line))
    end
  end
end

-- Helper to shift an entire grid vertically by dy pixels (padding with dots)
local function shift_grid_y(rows, dy)
  local h = #rows
  local w = #rows[1]
  local blank = string.rep(".", w)
  local out = {}
  for y = 1, h do
    local sy = y - dy
    if sy >= 1 and sy <= h then
      out[y] = rows[sy]
    else
      out[y] = blank
    end
  end
  return out
end

-- Helper to paint a single pixel onto a grid copy
local function copy_grid(rows)
  local out = {}
  for i = 1, #rows do out[i] = rows[i] end
  return out
end

local function set_px(rows, x, y, ch)
  -- 0-indexed x, y
  local line = rows[y + 1]
  if not line or x < 0 or x >= #line then return end
  rows[y + 1] = line:sub(1, x) .. ch .. line:sub(x + 2)
end

local function stamp_pixels(img, list)
  for _, p in ipairs(list) do
    local col = KEY[p[3]]
    if col and p[1] >= 0 and p[1] < img.width and p[2] >= 0 and p[2] < img.height then
      img:putPixel(p[1], p[2], col)
    end
  end
end

-- ============================================================================
-- 1. PROJECTILE_BOLT (16x16, 2 frames, drawn pointing UP)
-- ============================================================================
local bolt_f0 = {
  ".......c........",
  "......cWc.......",
  ".....cWWWc......",
  "....CWgWgWC.....",
  "....CWgggWC.....",
  "....TCWgWCT.....",
  "....TCcWcCT.....",
  ".....TCcCT......",
  ".....TCcCT......",
  "......TCT.......",
  ".....C.C.C......",
  "......TcT.......",
  ".......C........",
  "......c.c.......",
  ".......C........",
  "................",
}

local bolt_f1 = {
  ".......W........",
  "......cWc.......",
  ".....cWWWc......",
  ".....CWgWC......",
  "....CWgggWC.....",
  "....TCcWcCT.....",
  ".....TCcCT......",
  ".....TCcCT......",
  "......TCT.......",
  ".....c.C.c......",
  "......TCT.......",
  ".......c........",
  ".....C...C......",
  ".......C........",
  "................",
  "................",
}

-- ============================================================================
-- 2. ORBIT_BLADE (16x16, 1 frame, 4-blade curved arcane steel chakram/shuriken)
-- ============================================================================
-- Built with exact 4-way rotational symmetry around (7.5, 7.5):
-- Circular hollow dark hub + metallic steel ring + 4 sweeping crescent blades
-- with glowing cyan arcane outer cutting edges (matches key_visual.jpg!).
local function draw_orbit_blade(img)
  local function put4(x, y, ch)
    local col = KEY[ch]
    local coords = {
      { x, y },
      { 15 - y, x },
      { 15 - x, 15 - y },
      { y, 15 - x },
    }
    for _, pt in ipairs(coords) do
      img:putPixel(pt[1], pt[2], col)
    end
  end
  local quad = {
    -- sweeping crescent blade tip (curving clockwise)
    { 9, 1, "C" }, { 10, 1, "c" }, { 11, 1, "C" },
    { 7, 2, "C" }, { 8, 2, "c" }, { 9, 2, "W" }, { 10, 2, "c" }, { 11, 2, "C" },
    { 6, 3, "K" }, { 7, 3, "S" }, { 8, 3, "W" }, { 9, 3, "c" }, { 10, 3, "C" },
    { 5, 4, "K" }, { 6, 4, "S" }, { 7, 4, "W" }, { 8, 4, "S" }, { 9, 4, "T" },
    -- circular steel collar surrounding center hub
    { 5, 5, "K" }, { 6, 5, "T" }, { 7, 5, "S" }, { 8, 5, "W" }, { 9, 5, "S" },
    { 6, 6, "S" }, { 7, 6, "T" }, { 8, 6, "S" },
    -- hollow dark center hub (2x2)
    { 7, 7, "K" },
  }
  for _, p in ipairs(quad) do
    put4(p[1], p[2], p[3])
  end
end

-- ============================================================================
-- 3. XP_GEM (16x16, 4 frames, emerald faceted crystal diamond; tinted in code)
-- ============================================================================
local gem_f0 = {
  "................",
  "................",
  ".......KK.......",
  "......KcxK......",
  ".....KcWxxK.....",
  "....KcWxxxXK....",
  "...KccxxxxXXK...",
  "...KcxXXXXzXK...",
  "...KcXXXXXzXK...",
  "....KXXXXzzK....",
  ".....KXXzzK.....",
  "......KzzK......",
  ".......KK.......",
  "................",
  "................",
  "................",
}

local gem_f1 = {
  "................",
  ".......KK.......",
  "..W...KcxK......",
  ".WcW.KcWxxK.....",
  "..W.KcWxxxXK....",
  "...KccxxxxXXK...",
  "...KcxXXXXzXK...",
  "...KcXXXXXzXK...",
  "....KXXXXzzK....",
  ".....KXXzzK.....",
  "......KzzK......",
  ".......KK.......",
  "................",
  "................",
  "................",
  "................",
}

local gem_f2 = {
  "................",
  "................",
  ".......KK.......",
  "......KcxK......",
  ".....KcWcxK.....",
  "....KcWWcxxK....",
  "...KccWWxxxXK...",
  "...KcxcXXXzXK...",
  "...KcXXXXXzXK...",
  "....KXXXXzzK....",
  ".....KXXzzK.....",
  "......KzzK......",
  ".......KK.......",
  "................",
  "................",
  "................",
}

local gem_f3 = {
  "................",
  "................",
  "................",
  ".......KK.......",
  "......KcxK......",
  ".....KcWxxK.....",
  "....KcWxxxXK....",
  "...KccxxxxXXK...",
  "...KcxXXXXzXK...",
  "...KcXXXXXzXK...",
  "....KXXXXzzK.c..",
  ".....KXXzzK.....",
  "......KzzK......",
  ".......KK.......",
  "................",
  "................",
}

-- ============================================================================
-- 4. ENEMY_SLIME (32x32, 4 frames, glossy purple jelly blob + golden eyes)
-- ============================================================================
local function draw_slime_frame(img, f)
  -- Squash & stretch parameters per frame (grounded around y=28)
  -- f=0: neutral, f=1: squashed wide, f=2: stretched tall, f=3: rebound settle
  local configs = {
    [0] = { cx = 16, base_y = 28, rx = 11.5, ry = 10.2, top_y = 9,  eye_y = 19, eye_dx = 4.5, drop_x = 26, drop_y = 7 },
    [1] = { cx = 16, base_y = 29, rx = 13.0, ry = 8.2,  top_y = 13, eye_y = 21, eye_dx = 5.2, drop_x = 27, drop_y = 5 },
    [2] = { cx = 16, base_y = 28, rx = 10.7, ry = 10.9, top_y = 8,  eye_y = 18, eye_dx = 4.2, drop_x = 25, drop_y = 4 },
    [3] = { cx = 16, base_y = 29, rx = 12.2, ry = 9.2,  top_y = 11, eye_y = 20, eye_dx = 4.8, drop_x = 26, drop_y = 6 },
  }
  local c = configs[f]
  local body = {}
  local function in_slime(x, y)
    if y > c.base_y then return false end
    local dy_base = c.base_y - y
    -- dome top + slightly wider plump bottom
    local cy = c.base_y - c.ry * 0.62
    local dx = (x - c.cx)
    local dy = (y - cy)
    if y <= cy then
      -- upper dome
      local nx = dx / (c.rx * 0.94)
      local ny = dy / (cy - c.top_y)
      return (nx * nx + ny * ny) <= 1.0
    else
      -- lower plump cheeks tapering nicely to flat-scalloped base
      local t = (y - cy) / (c.base_y - cy) -- 0..1
      local w_here = c.rx * (0.94 + 0.10 * math.sin(t * math.pi * 0.85))
      if y >= c.base_y - 1 then
        w_here = w_here - 1.2
      end
      return math.abs(dx) <= w_here
    end
  end

  -- 1. Fill interior + shading
  for y = 0, 31 do
    body[y] = {}
    for x = 0, 31 do
      if in_slime(x + 0.5, y + 0.5) then
        body[y][x] = true
      end
    end
  end

  -- 2. Draw crisp 1px ink outline + 4-tone glossy jelly shading
  local cy = c.base_y - c.ry * 0.62
  for y = 0, 31 do
    for x = 0, 31 do
      if body[y][x] then
        -- Check if neighbor is outside -> outline
        local edge = not (body[y - 1] and body[y - 1][x])
                  or not (body[y + 1] and body[y + 1][x])
                  or not body[y][x - 1]
                  or not body[y][x + 1]
        if edge then
          img:putPixel(x, y, KEY["K"])
        else
          -- Inner jelly shading
          local col = KEY["P"] -- vibrant purple mid
          -- Bottom deep purple base band
          if y >= c.base_y - 3 then
            col = KEY["V"]
          elseif y >= c.base_y - 6 then
            col = KEY["v"]
          end
          -- Right side shadow crescent
          if (x - c.cx) > c.rx * 0.52 and y > c.top_y + 3 then
            if col == KEY["P"] then col = KEY["v"] end
          end
          -- Inner dark rim near left/bottom edge
          if y >= c.base_y - 4 and math.abs(x - c.cx) > c.rx * 0.65 then
            col = KEY["V"]
          end
          -- Upper-left bright lavender sheen
          local hx = (x - (c.cx - c.rx * 0.34)) / (c.rx * 0.45)
          local hy = (y - (c.top_y + 3.5)) / 3.2
          if (hx * hx + hy * hy) <= 1.0 and y > c.top_y + 1 then
            col = KEY["p"]
          end
          -- Rim highlight just under top dome edge
          if y == c.top_y + 2 and x >= c.cx - c.rx * 0.45 and x <= c.cx + c.rx * 0.25 then
            col = KEY["p"]
          end
          img:putPixel(x, y, col)
        end
      end
    end
  end

  -- 3. Crisp white glossy specular highlight spots (top-left)
  local sx = math.floor(c.cx - c.rx * 0.42)
  local sy = c.top_y + 3
  stamp_pixels(img, {
    { sx,     sy,     "W" },
    { sx + 1, sy,     "W" },
    { sx - 1, sy + 1, "W" },
    { sx,     sy + 1, "p" },
    { sx + 3, sy - 1, "W" },
  })

  -- 4. Subtle dark-purple bottom sheen strip on jelly rim
  for bx = -5, 4 do
    img:putPixel(math.floor(c.cx + bx), c.base_y - 3, KEY["v"])
  end

  -- 5. Expressive glowing golden eyes (matches key_visual.jpg!)
  local lx = math.floor(c.cx - c.eye_dx)
  local rx = math.floor(c.cx + c.eye_dx) - 2
  local ey = c.eye_y
  local function draw_eye(ex, wy)
    -- dark socket shadow border for pop
    stamp_pixels(img, {
      { ex,     wy - 1, "V" }, { ex + 1, wy - 1, "V" },
      { ex - 1, wy,     "V" }, { ex + 2, wy,     "V" },
      { ex - 1, wy + 1, "V" }, { ex + 2, wy + 1, "V" },
      { ex,     wy + 2, "V" }, { ex + 1, wy + 2, "V" },
      -- glowing eye interior (2x2 gold + white top-left glint + warm orange bottom)
      { ex,     wy,     "W" }, { ex + 1, wy,     "g" },
      { ex,     wy + 1, "g" }, { ex + 1, wy + 1, "o" },
    })
  end
  draw_eye(lx, ey)
  draw_eye(rx, ey)

  -- 6. Floating glossy jelly droplet top-right (signature detail from reference!)
  local dx, dy = c.drop_x, c.drop_y
  stamp_pixels(img, {
    { dx,     dy - 1, "K" },
    { dx - 1, dy,     "K" }, { dx, dy, "p" }, { dx + 1, dy, "K" },
    { dx - 1, dy + 1, "K" }, { dx, dy + 1, "P" }, { dx + 1, dy + 1, "K" },
    { dx,     dy + 2, "K" },
  })
end

-- ============================================================================
-- 5. ENEMY_IMP (32x32, 4 frames, dark crimson horned imp runner)
-- ============================================================================
-- Hand-crafted 32x32 pixel grids for razor-sharp silhouette and lively hop!
local imp_f0 = {
  "................................",
  "................................",
  ".......KK..............KK.......",
  "......KeK..............KeK......",
  ".....KeEK..............KEeK.....",
  ".....KEXK....KKKKKK....KEEK.....", -- fixed below: E instead of X
  "......KEKKKKKrrrrrrKKKKKEK......",
  ".......KKrrRRRRRRRRrrKK.........",
  "......KKrRRRRRRRRRRRRrKK........",
  ".....KmrRRrrrrrrrrrrRRrmK.......",
  "....KmmrRrrrrmmmmrrrrRrmmK......",
  "....KKmrKooKrrrrrrKooKrmKK......",
  ".....KKmrKogKrrrrKgoKrmKK.......",
  "......KmmrKKrrrrrrKKrmmK........",
  ".......KmmrrrmmmmrrrmmK.........",
  "........KmmrKeKKerrmmK..........",
  ".........KKmmrrrrrmmKK..........",
  "......KK..KKmmrrrmmKK..KK.......",
  ".....KeK.KmrRRRRRRrmK.KeK.......",
  "....KrKKKmmrrRRRRrrmmKKKrK......",
  "....KrmmmmrRrrrrrrRrmmmmrK......",
  "....KKmmmKmrrmmmmrrmKmmmKK......",
  "......KK.KmmrrrrrrmmK.KK...KK...",
  ".........KmmrmmmrmmmK.....KrK...",
  "..........KKmmmmmmKK.....KmrK...",
  ".........KmmKmmmmKmmK...KmmK....",
  "........KmmrK.KK.KrmmKKKmmK.....",
  "........KrmK......KmmrKKK.......",
  ".......KeKK........KrmK.........",
  ".......KK..........KKeK.........",
  "....................KK..........",
  "................................",
}
-- Fix row 6 (index 6) typo 'X' -> 'E'
imp_f0[6] = ".....KEEK....KKKKKK....KEEK....."

-- Frame 1: Airborne hop (-2px up), legs tucked, arms raised wide!
local imp_f1 = {
  ".......KK..............KK.......",
  "......KeK..............KeK......",
  ".....KeEK..............KEeK.....",
  ".....KEEK....KKKKKK....KEEK.....",
  "......KEKKKKKrrrrrrKKKKKEK......",
  ".......KKrrRRRRRRRRrrKK.........",
  "......KKrRRRRRRRRRRRRrKK........",
  ".....KmrRRrrrrrrrrrrRRrmK.......",
  "....KmmrRrrrrmmmmrrrrRrmmK......",
  "....KKmrKooKrrrrrrKooKrmKK......",
  ".....KKmrKogKrrrrKgoKrmKK.......",
  "......KmmrKKrrrrrrKKrmmK........",
  ".......KmmrrrmmmmrrrmmK.........",
  "........KmmrKeKKerrmmK..........",
  "....KK...KKmmrrrrrmmKK...KK.....",
  "...KeK...KKmmrrrmmKK.....KeK....",
  "...KrKK.KmrRRRRRRrmK...KKrK.....",
  "...KrmmKKmmrrRRRRrrmmKKmmrK.....",
  "....KKmmmrRrrrrrrRrmmmmKK.......",
  "......KK.KmrrmmmmrrmK.KK........",
  ".........KmmrrrrrrmmK......KK...",
  ".........KmmrmmmrmmmK.....KrK...",
  "..........KKmmmmmmKK.....KmrK...",
  "........KKmmKmmmmKmmKK..KmmK....",
  ".......KmmrK..KK..KrmmKKmmK.....",
  ".......KeKK........KKKeKKK......",
  ".......KK............KK.........",
  "................................",
  "................................",
  "................................",
  "................................",
  "................................",
}

-- Frame 2: Opposite stride (right leg down, left leg back, tail left), +1px bounce
local imp_f2 = {
  "................................",
  "................................",
  "................................",
  ".......KK..............KK.......",
  "......KeK..............KeK......",
  ".....KeEK..............KEeK.....",
  ".....KEEK....KKKKKK....KEEK.....",
  "......KEKKKKKrrrrrrKKKKKEK......",
  ".......KKrrRRRRRRRRrrKK.........",
  "......KKrRRRRRRRRRRRRrKK........",
  ".....KmrRRrrrrrrrrrrRRrmK.......",
  "....KmmrRrrrrmmmmrrrrRrmmK......",
  "....KKmrKooKrrrrrrKooKrmKK......",
  ".....KKmrKogKrrrrKgoKrmKK.......",
  "......KmmrKKrrrrrrKKrmmK........",
  ".......KmmrrrmmmmrrrmmK.........",
  "........KmmrKeKKerrmmK..........",
  ".........KKmmrrrrrmmKK..........",
  "......KK..KKmmrrrmmKK..KK.......",
  ".....KeK.KmrRRRRRRrmK.KeK.......",
  "....KrKKKmmrrRRRRrrmmKKKrK......",
  "....KrmmmmrRrrrrrrRrmmmmrK......",
  "...KK.KK.KmrrmmmmrrmK.KK........",
  "...KrK...KmmrrrrrrmmK...........",
  "...KrmK..KmmrmmmrmmmK...........",
  "....KmmK..KKmmmmmmKK............",
  ".....KmmKKmmKmmmmKmmK...........",
  "......KKKrmmK.KK.KrmmK..........",
  ".........KmrK.....KmrK..........",
  ".........KeKK......KKeK.........",
  ".........KK.........KK..........",
  "................................",
}

-- Frame 3: Mid-hop (-1px up), ready to pounce!
local imp_f3 = {
  "................................",
  ".......KK..............KK.......",
  "......KeK..............KeK......",
  ".....KeEK..............KEeK.....",
  ".....KEEK....KKKKKK....KEEK.....",
  "......KEKKKKKrrrrrrKKKKKEK......",
  ".......KKrrRRRRRRRRrrKK.........",
  "......KKrRRRRRRRRRRRRrKK........",
  ".....KmrRRrrrrrrrrrrRRrmK.......",
  "....KmmrRrrrrmmmmrrrrRrmmK......",
  "....KKmrKooKrrrrrrKooKrmKK......",
  ".....KKmrKogKrrrrKgoKrmKK.......",
  "......KmmrKKrrrrrrKKrmmK........",
  ".......KmmrrrmmmmrrrmmK.........",
  "........KmmrKeKKerrmmK..........",
  ".....KK..KKmmrrrrrmmKK..KK......",
  "....KeK..KKmmrrrmmKK....KeK.....",
  "....KrKKKmrRRRRRRrmKK..KKrK.....",
  "....KrmmmmrrRRRRrrmmmKKmmrK.....",
  ".....KKmmrRrrrrrrRrmmmmKK.......",
  ".........KmrrmmmmrrmK...........",
  ".........KmmrrrrrrmmK...........",
  ".........KmmrmmmrmmmK....KK.....",
  "..........KKmmmmmmKK....KrK.....",
  ".........KmmKmmmmKmmK..KmrK.....",
  "........KmmrK.KK.KrmmKKmmK......",
  "........KeKK......KKKeKKK.......",
  "........KK..........KK..........",
  "................................",
  "................................",
  "................................",
  "................................",
}

-- ============================================================================
-- 6. PLAYER_IDLE (32x48, 4 frames, hooded teal-cloak arcane mage + staff)
-- ============================================================================
-- Matches key_visual.jpg & expanded_midrun_mockup.jpg:
-- Deep teal hooded cloak, bright cyan glowing eyes (blinks on f=2),
-- cyan arcane trim, leather belt + gold clasp, dark boots, ornate staff with
-- pulsing cyan crystal on the right!
local player_f0 = {
  "................................", --  0
  "................................", --  1
  "................................", --  2
  "................................", --  3
  "................................", --  4
  ".............KKKK...............", --  5 hood tip
  "...........KKtTTdKK.............", --  6
  "..........KtTTTdddDK............", --  7
  ".........KtTTddddDDDK...........", --  8
  "........KtTTKKKKKKKKDK....KK....", --  9 crystal top starts
  "........KtTKkkkkkkkkDK...KccK...", -- 10 (fixed k->K below)
  "........KTTKKKKKKKKKDK..KcWWcK..", -- 11
  ".......KtTDKKKKKKKKKDDK.KCWWCK..", -- 12
  ".......KTTDKccKKKccKDDK..KCCK...", -- 13 glowing cyan eyes!
  ".......KTTDKCCKKKCCKDDK.KgGGgK..", -- 14 staff gold cradle
  "........KTDKKKKKKKKKDK..KGGGGK..", -- 15
  "........KTDKKKKKKKKKDK...KGGK...", -- 16
  ".........KDDKKKKKKKDK....KbBK...", -- 17 staff shaft
  "........KKttCCCCCCttKK...KbBK...", -- 18 arcane cyan collar trim
  "......KKttTTTTggTTTTddKK.KbBK...", -- 19 mantle + gold clasp
  ".....KtTTTddddGGddddDDDK.KbBK...", -- 20
  "....KtTTddTTTddddTTTddDDKKbBK...", -- 21
  "....KtTddTTTTddddTTTTddDKgbBK...", -- 22 right hand gripping staff
  "...KtTdDTTTTddddddTTTTddKbBK....", -- 23
  "...KtTdDTTTddddddddTTTddKgBK....", -- 24
  "...KTTdDTTTddddddddTTddDKbBK....", -- 25
  "..KtTdDDTTTddddddddTTddDKbBK....", -- 26
  "..KTTdDDdTTddddddddTTdDDKbBK....", -- 27
  "..KTTdDDKbbbGGggGGbbbKDDKbBK....", -- 28 leather belt + gold buckle
  "..KTddDDKBBBBGggGBBBBKDDKbBK....", -- 29
  ".KtTdDDDKTTTTddddTTTTKDDKbBK....", -- 30 flowing cape left + robe
  ".KTtdDDDTTTTddddddTTTTDDKbBK....", -- 31
  ".KTTdDDDTTTTddddddTTTTDDKbBK....", -- 32
  ".KTddDDDTTTddddddddTTTDDKbBK....", -- 33
  "KTtddDDDTTTddddddddTTTDDKbBK....", -- 34
  "KTTdDDDDTTddddddddddTTDDKbBK....", -- 35
  "KTddDDDDTTddddddddddTTDDKbBK....", -- 36
  ".KddDDDDTCCCCCCCCCCCCDDDKbBK....", -- 37 bright cyan robe hem trim
  ".KKdDDDDTccCCCCCCCCccDDDKbBK....", -- 38
  "..KKDDDDDddddddddddddDDDKbBK....", -- 39
  "....KKKKKDDDDDDDDDDDDKKKKbBK....", -- 40
  "........KKbBBK..KbBBKK...KbBK...", -- 41 leather boots
  "........KbBBBK..KbBBBK...KbBK...", -- 42
  "........KbBBBK..KbBBBK...KbBK...", -- 43
  ".......KbBBBBK..KbBBBBK..KGGK...", -- 44 staff ferrule
  ".......KKKKKKK..KKKKKKK...KK....", -- 45
  "................................", -- 46
  "................................", -- 47
}
player_f0[11] = "........KtTKKKKKKKKKDK...KccK..."

-- Let's make sure staff column is aligned cleanly across rows 9..45!
-- Let's rebuild player_idle cleanly using a compositional generator per frame so
-- the hood, cloak sway, breathing bob, eye blink, and staff crystal pulse are
-- 100% crisp and pixel-accurate with zero row misalignment!
local function draw_player_frame(img, f)
  -- f=0: neutral, f=1: breathe down +1, f=2: neutral + eye blink, f=3: breathe down +1 + cape sway
  local bob = (f == 1 or f == 3) and 1 or 0
  local staff_bob = (f == 1 or f == 2) and 1 or 0
  local blink = (f == 2)

  -- Base upper body + robe (32x48), drawn with vertical offset = bob for torso/hood,
  -- boots fixed firmly at y=41..45 so character never slides on the ground!
  local upper = {
    "................................", --  0
    "................................", --  1
    "................................", --  2
    "................................", --  3
    "................................", --  4
    "............KKKK................", --  5 hood peak
    "..........KKtTTdKK..............", --  6
    ".........KtTTTdddDK.............", --  7
    "........KtTTddddDDDK............", --  8
    ".......KtTTKKKKKKKKDK...........", --  9
    ".......KtTKKKKKKKKKDK...........", -- 10
    ".......KTTKKKKKKKKKDK...........", -- 11
    "......KtTDKKKKKKKKKDDK..........", -- 12
    "......KTTDKccKKKccKDDK..........", -- 13 eyes row 1
    "......KTTDKCCKKKCCKDDK..........", -- 14 eyes row 2
    ".......KTDKKKKKKKKKDK...........", -- 15
    ".......KTDKKKKKKKKKDK...........", -- 16
    "........KDDKKKKKKKDK............", -- 17
    ".......KKttCCCCCCttKK...........", -- 18 arcane cyan collar
    ".....KKttTTTTggTTTTddKK.........", -- 19 mantle + gold clasp
    "....KtTTTddddGGddddDDDK.........", -- 20
    "...KtTTddTTTddddTTTddDDK........", -- 21
    "...KtTddTTTTddddTTTTddDDKK......", -- 22
    "..KtTdDTTTTddddddTTTTddDdbK.....", -- 23 right arm reaching to staff
    "..KtTdDTTTddddddddTTTddDbBK.....", -- 24
    "..KTTdDTTTddddddddTTddDDKK......", -- 25
    ".KtTdDDTTTddddddddTTddDDK.......", -- 26
    ".KTTdDDdTTddddddddTTdDDDK.......", -- 27
    ".KTTdDDKbbbGGggGGbbbKDDDK.......", -- 28 belt + gold buckle
    ".KTddDDKBBBBGggGBBBBKDDDK.......", -- 29
    "KtTdDDDKTTTTddddTTTTKDDDK.......", -- 30
    "KTtdDDDTTTTddddddTTTTDDDK.......", -- 31
    "KTTdDDDTTTTddddddTTTTDDDK.......", -- 32
    "KTddDDDTTTddddddddTTTDDDK.......", -- 33
    "KTddDDDTTTddddddddTTTDDDK.......", -- 34
    ".KTdDDDDTTddddddddddTTDDK.......", -- 35
    ".KddDDDDTTddddddddddTTDDK.......", -- 36
    "..KdDDDDTCCCCCCCCCCCCDDDK.......", -- 37 cyan trim hem
    "..KKDDDDTccCCCCCCCCccDDDK.......", -- 38
    "...KDDDDDddddddddddddDDDK.......", -- 39
    "....KKKKKDDDDDDDDDDDDKKKK.......", -- 40
    "................................", -- 41
    "................................", -- 42
    "................................", -- 43
    "................................", -- 44
    "................................", -- 45
    "................................", -- 46
    "................................", -- 47
  }

  local g = copy_grid(upper)

  -- Eye blink on frame 2
  if blink then
    g[14] = "......KTTDKKKKKKKKKDDK.........."
    g[15] = "......KTTDKTTKKKTTKDDK.........." -- faint closed-eye cyan slit
  end

  -- Subtle cape hem flutter on frames 1 & 3 (smooth cloth curve)
  if f == 1 then
    g[30] = ".KtTdDDKTTTTddddTTTTKDDDK......."
    g[31] = "KtTdDDDKTTTTddddTTTTKDDDK......."
    g[32] = "KTtdDDDTTTTddddddTTTTDDDK......."
    g[33] = "KTTdDDDTTTTddddddTTTTDDDK......."
    g[34] = "KTddDDDTTTddddddddTTTDDDK......."
    g[35] = ".KTdDDDDTTddddddddddTTDDK......."
  elseif f == 3 then
    g[30] = ".KtTdDDKTTTTddddTTTTKDDDK......."
    g[31] = ".KTdDDDKTTTTddddTTTTKDDDK......."
    g[32] = "KtTdDDDTTTTddddddTTTTDDDK......."
    g[33] = "KTtdDDDTTTTddddddTTTTDDDK......."
    g[34] = "KTTdDDDTTTddddddddTTTDDDK......."
    g[35] = ".KTdDDDDTTddddddddddTTDDK......."
  end

  -- Draw boots first (fixed to ground y=40..45)
  local boots = {
    -- left boot (x=8..14, y=40..45)
    { 9, 40, "K" }, { 10, 40, "b" }, { 11, 40, "B" }, { 12, 40, "B" }, { 13, 40, "K" },
    { 9, 41, "K" }, { 10, 41, "b" }, { 11, 41, "b" }, { 12, 41, "B" }, { 13, 41, "K" },
    { 9, 42, "K" }, { 10, 42, "b" }, { 11, 42, "B" }, { 12, 42, "B" }, { 13, 42, "K" },
    { 8, 43, "K" }, { 9, 43, "b" }, { 10, 43, "b" }, { 11, 43, "B" }, { 12, 43, "B" }, { 13, 43, "K" },
    { 8, 44, "K" }, { 9, 44, "B" }, { 10, 44, "B" }, { 11, 44, "B" }, { 12, 44, "B" }, { 13, 44, "K" },
    { 8, 45, "K" }, { 9, 45, "K" }, { 10, 45, "K" }, { 11, 45, "K" }, { 12, 45, "K" }, { 13, 45, "K" },
    -- right boot (x=17..23, y=40..45)
    { 17, 40, "K" }, { 18, 40, "b" }, { 19, 40, "B" }, { 20, 40, "B" }, { 21, 40, "K" },
    { 17, 41, "K" }, { 18, 41, "b" }, { 19, 41, "b" }, { 20, 41, "B" }, { 21, 41, "K" },
    { 17, 42, "K" }, { 18, 42, "b" }, { 19, 42, "B" }, { 20, 42, "B" }, { 21, 42, "K" },
    { 17, 43, "K" }, { 18, 43, "b" }, { 19, 43, "b" }, { 20, 43, "B" }, { 21, 43, "B" }, { 22, 43, "K" },
    { 17, 44, "K" }, { 18, 44, "B" }, { 19, 44, "B" }, { 20, 44, "B" }, { 21, 44, "B" }, { 22, 44, "K" },
    { 17, 45, "K" }, { 18, 45, "K" }, { 19, 45, "K" }, { 20, 45, "K" }, { 21, 45, "K" }, { 22, 45, "K" },
  }
  stamp_pixels(img, boots)

  -- Draw bobbing upper body + cloak on top of boots
  assert_grid("player_idle", f, g, 32, 48)
  draw_grid(img, g, 0, bob)

  -- Draw arcane staff on the right (x=25..30, y=8..45)
  local sx = 27
  local sy = staff_bob
  -- Shaft (y=17..43)
  for y = 17 + sy, 43 do
    img:putPixel(sx - 1, y, KEY["K"])
    img:putPixel(sx,     y, KEY["b"])
    img:putPixel(sx + 1, y, KEY["B"])
    img:putPixel(sx + 2, y, KEY["K"])
  end
  -- Gold grip band near hand (y=23..25)
  local hy = 23 + bob
  stamp_pixels(img, {
    { sx - 2, hy,     "K" }, { sx - 1, hy,     "g" }, { sx, hy,     "G" }, { sx + 1, hy,     "G" }, { sx + 2, hy,     "K" },
    { sx - 2, hy + 1, "K" }, { sx - 1, hy + 1, "b" }, { sx, hy + 1, "g" }, { sx + 1, hy + 1, "G" }, { sx + 2, hy + 1, "K" },
  })
  -- Bottom gold ferrule
  stamp_pixels(img, {
    { sx - 1, 43, "K" }, { sx, 43, "g" }, { sx + 1, 43, "G" }, { sx + 2, 43, "K" },
    { sx - 1, 44, "K" }, { sx, 44, "G" }, { sx + 1, 44, "G" }, { sx + 2, 44, "K" },
    { sx,     45, "K" }, { sx + 1, 45, "K" },
  })
  -- Ornate gold staff cradle (y=14..17)
  local cy = 14 + sy
  stamp_pixels(img, {
    { sx - 2, cy - 1, "K" }, { sx + 3, cy - 1, "K" },
    { sx - 2, cy,     "K" }, { sx - 1, cy,     "g" }, { sx + 2, cy,     "G" }, { sx + 3, cy,     "K" },
    { sx - 2, cy + 1, "K" }, { sx - 1, cy + 1, "g" }, { sx, cy + 1, "g" }, { sx + 1, cy + 1, "G" }, { sx + 2, cy + 1, "G" }, { sx + 3, cy + 1, "K" },
    { sx - 1, cy + 2, "K" }, { sx,     cy + 2, "G" }, { sx + 1, cy + 2, "G" }, { sx + 2, cy + 2, "K" },
  })
  -- Pulsing cyan arcane crystal inside cradle (y=8..14)
  local core1 = (f == 1 or f == 3) and "W" or "c"
  local core2 = (f == 1) and "W" or "C"
  stamp_pixels(img, {
    { sx,     cy - 6, "K" }, { sx + 1, cy - 6, "K" },
    { sx - 1, cy - 5, "K" }, { sx,     cy - 5, "c" }, { sx + 1, cy - 5, "C" }, { sx + 2, cy - 5, "K" },
    { sx - 2, cy - 4, "K" }, { sx - 1, cy - 4, "c" }, { sx,     cy - 4, "W" }, { sx + 1, cy - 4, core1 }, { sx + 2, cy - 4, "C" }, { sx + 3, cy - 4, "K" },
    { sx - 2, cy - 3, "K" }, { sx - 1, cy - 3, "C" }, { sx,     cy - 3, core1 }, { sx + 1, cy - 3, core2 }, { sx + 2, cy - 3, "T" }, { sx + 3, cy - 3, "K" },
    { sx - 1, cy - 2, "K" }, { sx,     cy - 2, "C" }, { sx + 1, cy - 2, "T" }, { sx + 2, cy - 2, "K" },
    { sx,     cy - 1, "C" }, { sx + 1, cy - 1, "T" },
  })
  -- Subtle arcane sparkle pixel above crystal on frames 1 & 3
  if f == 1 then
    img:putPixel(sx, cy - 8, KEY["c"])
    img:putPixel(sx + 2, cy - 7, KEY["C"])
  elseif f == 3 then
    img:putPixel(sx + 1, cy - 8, KEY["W"])
    img:putPixel(sx - 1, cy - 7, KEY["c"])
  end
end

-- ============================================================================
-- 7. ENEMY_SKELETON (48x48, 4 frames, chunky dungeon bone bruiser)
-- ============================================================================
-- Built with SOLIDLY CONNECTED joints (skull->neck->clavicle->shoulders->arms,
-- ribcage->spine->pelvis->femurs->feet), 1px ink outline, 4-tone bone ramp!
local function draw_skeleton_frame(img, f)
  -- f=0: left step fwd, f=1: passing high (-1px), f=2: right step fwd, f=3: passing high (-1px)
  local bob = (f == 1 or f == 3) and -1 or 0
  local jaw_open = (f == 1) and 1 or 0

  -- 1. Legs — start inside pelvis hip sockets (y=32) so there is NEVER a gap!
  local l_leg_y = (f == 0) and 1 or ((f == 2) and -1 or 0)
  local r_leg_y = (f == 2) and 1 or ((f == 0) and -1 or 0)
  local l_leg_x = (f == 0) and -1 or 0
  local r_leg_x = (f == 2) and 1 or 0

  local leg_l = {
    "..KKKK..", -- hip socket joint (overlapped by pelvis)
    ".KWeEsK.",
    "..KeEsK.",
    "..KeEsK.",
    "..KeEsK.",
    ".KWeEsK.", -- knee joint knob
    ".KeEEsK.",
    "..KeEsK.",
    "..KeEsK.",
    "..KeEsK.",
    ".KeeeEK.",
    "KeeeEEsK", -- bony foot
    "KKKKKKKK",
  }
  local leg_r = {
    "..KKKK..", -- hip socket joint (overlapped by pelvis)
    ".KsEeWK.",
    ".KsEeK..",
    ".KsEeK..",
    ".KsEeK..",
    ".KsEeWK.", -- knee joint knob
    ".KsEEeK.",
    ".KsEeK..",
    ".KsEeK..",
    ".KsEeK..",
    ".KEeeeK.",
    "KsEEeeeK", -- bony foot
    "KKKKKKKK",
  }
  draw_grid(img, leg_l, 16 + l_leg_x, 32 + bob + l_leg_y)
  draw_grid(img, leg_r, 24 + r_leg_x, 32 + bob + r_leg_y)

  -- 2. Swinging bony arms — anchored directly into shoulder joints (x=14 & x=33)!
  local l_arm_y = (f == 2) and 1 or ((f == 0) and -1 or 0)
  local r_arm_y = (f == 0) and 1 or ((f == 2) and -1 or 0)
  local arm_l = {
    ".....KKKK", -- shoulder socket
    "...KKWeEK",
    "..KWeEeKK",
    "..KeEsK..",
    ".KWeEsK..", -- elbow
    ".KeEsK...",
    ".KeEsK...",
    "KWeEsK...",
    "KeEKsK...", -- bony clawed hand
    "KK.KK....",
  }
  local arm_r = {
    "KKKK.....", -- shoulder socket
    "KeEWK....",
    "KKeEeWK..",
    "..KsEeK..",
    "..KsEeWK.", -- elbow
    "...KsEeK.",
    "...KsEeK.",
    "...KsEeWK",
    "...KsKeEK", -- bony clawed hand
    "....KK.KK",
  }
  -- Draw arms with slight vertical swing while keeping shoulder ball attached
  draw_grid(img, arm_l, 8,  20 + bob + l_arm_y)
  draw_grid(img, arm_r, 31, 20 + bob + r_arm_y)

  -- 3. Neck + Broad Clavicle + Wide Curved Ribcage + Spine + Pelvis (20px wide, x=14..33, y=17..35)
  local torso = {
    ".......KKKKKK.......", -- 0 neck upper (connects into skull jaw!)
    ".......KWeEsK.......", -- 1 neck vertebrae
    "....KKKWeEEesKKK....", -- 2 clavicle + shoulders
    ".KKKWeeeEEEEeeesKKK.", -- 3 shoulder sockets + upper chest
    ".KWeEKKWeeeeEKKeeSK.", -- fixed S->s below
    ".KKsKKKeEKKKeEKKsKK.", -- 5 dark inter-rib gap
    "..KKWeeeEKKeeeEsKK..", -- 6 rib 2
    "..KKsKKKeEKKKeKsKK..", -- 7 dark inter-rib gap
    "...KWeeeEKKeeeEsK...", -- 8 rib 3
    "...KKssKKeEKssKK....", -- 9 lower ribs
    "......KKWeEsKK......", -- 10 lumbar spine
    "......KKWeEsKK......", -- 11 spine
    "....KKWWeeeeEsKK....", -- 12 pelvis top
    "...KWeEeEEEEeEesK...", -- 13 pelvis crest
    "...KeEKsKKKKsKEsK...", -- 14 hip sockets
    "....KKK..KK..KKK....", -- 15
  }
  torso[5] = ".KWeEKKWeeeeEKKeesK."
  draw_grid(img, torso, 14, 17 + bob)

  -- 4. Iconic Large Shaded Skull (x=15..32, y=3..18 — connects right onto neck y=17..18!)
  local skull = {
    ".....KKKKKKKK.....", -- 0
    "...KKWWeeeeEEKK...", -- 1 crown highlight
    "..KWWWeeeeeeEEsK..", -- 2
    ".KWWeeeeeeeeEEssK.", -- 3
    ".KWWeeeeeeeeEEssK.", -- 4
    ".KWeeeEeeeeEeeEsK.", -- 5 brow ridge
    ".KeEKKKKeeKKKKEsK.", -- 6 eye sockets top
    ".KeEKKKKeeKKKKEsK.", -- 7 eye sockets mid
    ".KeEKKKKeeKKKKEsK.", -- 8 eye sockets low
    "..KEeKKKKeKKKeEK..", -- 9 cheekbones + nose
    "..KeeeEKKeKEeesK..", -- 10 nasal cavity
    "...KeeeeEEeeEsK...", -- 11 upper jaw
    "....KKeKeKeEKK....", -- 12 teeth
    "....KKsKsKssKK....", -- 13 lower jaw
    ".....KKKKKKKK.....", -- 14
  }
  if jaw_open == 1 then
    skull[13] = "....KKeKeKeEKK...."
    skull[14] = "....KKKKKKKKKK...."
    skull[15] = "....KKsEsEssKK...."
    skull[16] = ".....KKKKKKKK....."
  end
  draw_grid(img, skull, 15, 4 + bob)
end

-- ============================================================================
-- Build all 7 Batch 1 sprites and save as .aseprite in art/sprites/
-- ============================================================================
local specs = {
  {
    name = "player_idle", w = 32, h = 48, frames = 4,
    draw = function(img, f) draw_player_frame(img, f) end,
  },
  {
    name = "enemy_slime", w = 32, h = 32, frames = 4,
    draw = function(img, f) draw_slime_frame(img, f) end,
  },
  {
    name = "enemy_imp", w = 32, h = 32, frames = 4,
    draw = function(img, f)
      local grids = { imp_f0, imp_f1, imp_f2, imp_f3 }
      assert_grid("enemy_imp", f, grids[f + 1], 32, 32)
      draw_grid(img, grids[f + 1], 0, 0)
    end,
  },
  {
    name = "enemy_skeleton", w = 48, h = 48, frames = 4,
    draw = function(img, f) draw_skeleton_frame(img, f) end,
  },
  {
    name = "projectile_bolt", w = 16, h = 16, frames = 2,
    draw = function(img, f)
      local grids = { bolt_f0, bolt_f1 }
      assert_grid("projectile_bolt", f, grids[f + 1], 16, 16)
      draw_grid(img, grids[f + 1], 0, 0)
    end,
  },
  {
    name = "orbit_blade", w = 16, h = 16, frames = 1,
    draw = function(img, f) draw_orbit_blade(img) end,
  },
  {
    name = "xp_gem", w = 16, h = 16, frames = 4,
    draw = function(img, f)
      local grids = { gem_f0, gem_f1, gem_f2, gem_f3 }
      assert_grid("xp_gem", f, grids[f + 1], 16, 16)
      draw_grid(img, grids[f + 1], 0, 0)
    end,
  },
}

-- Ensure output folder exists via Aseprite's app.fs
app.fs.makeDirectory(OUT_DIR)

for _, s in ipairs(specs) do
  local spr = Sprite(s.w, s.h, ColorMode.RGB)
  local layer = spr.layers[1]
  layer.name = "sprite"
  for f = 2, s.frames do
    spr:newEmptyFrame(f)
    spr:newCel(layer, f)
  end
  for f = 1, s.frames do
    s.draw(layer:cel(f).image, f - 1)
  end
  local p = Palette(#PAL)
  for i, col in ipairs(PAL) do
    p:setColor(i - 1, col)
  end
  spr:setPalette(p)
  local out_path = OUT_DIR .. s.name .. ".aseprite"
  spr.filename = out_path
  spr:saveAs(out_path)
  print(string.format("wrote %s (%dx%d, frames=%d)", out_path, s.w, s.h, s.frames))
end
