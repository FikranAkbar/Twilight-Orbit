-- build_placeholders.lua — Dungeon Orbit placeholder sprites (GDD v0.3 section 6)
-- Run:  aseprite -b --script art/placeholder/build_placeholders.lua
-- Then export PNG sheets:  aseprite -b art/placeholder/<name>.aseprite --sheet assets/<dir>/<name>.png
-- Grid 16 px, display x3 in game, 20-colour palette. Every frame is drawn on the full canvas.

local ROOT = "/Users/fikranakbar/Projects/games/dungeon-orbit/"
local ART = ROOT .. "art/placeholder/"

local function C(r, g, b) return Color(r, g, b) end
local PAL = {
  C(27, 32, 39),   C(42, 50, 60),   C(58, 69, 82),      -- 1-3  stone dark / mid / light
  C(40, 58, 38),   C(61, 90, 52),                        -- 4-5  moss dark / light
  C(111, 227, 255), C(183, 244, 255), C(43, 127, 158),   -- 6-8  cyan, cyan bright, cyan dim
  C(139, 75, 216), C(90, 47, 143),                       -- 9-10 purple, purple dark
  C(217, 58, 74),  C(143, 34, 48),                       -- 11-12 red, red dark
  C(230, 224, 208), C(179, 171, 152),                    -- 13-14 bone, bone shade
  C(255, 209, 102), C(184, 134, 47),                     -- 15-16 gold, gold dark
  C(110, 240, 176), C(87, 215, 107),                     -- 17-18 gem green, hp green
  C(242, 247, 252), C(7, 9, 12),                         -- 19-20 white, black
}
local STONE_D, STONE_M, STONE_L, MOSS_D, MOSS, CYAN, CYAN_B, CYAN_D, PURPLE, PURPLE_D, RED, RED_D, BONE, BONE_D, GOLD, GOLD_D, GREEN, HP, WHITE, BLACK = table.unpack(PAL)

local function rect(img, x0, y0, w, h, c)
  for y = y0, y0 + h - 1 do
    for x = x0, x0 + w - 1 do
      img:putPixel(x, y, c)
    end
  end
end

local function px(img, x, y, c)
  img:putPixel(x, y, c)
end

local function diamond(img, cx, cy, rx, ry, c)
  for y = -ry, ry do
    for x = -rx, rx do
      if math.abs(x) / rx + math.abs(y) / ry <= 1.0 then
        img:putPixel(cx + x, cy + y, c)
      end
    end
  end
end

local function disc(img, cx, cy, r, c)
  for y = -r, r do
    for x = -r, r do
      if x * x + y * y <= r * r then img:putPixel(cx + x, cy + y, c) end
    end
  end
end

local function ellipse(img, cx, cy, rx, ry, c)
  for y = -ry, ry do
    for x = -rx, rx do
      if (x * x) / (rx * rx) + (y * y) / (ry * ry) <= 1.0 then img:putPixel(cx + x, cy + y, c) end
    end
  end
end

local function ring(img, cx, cy, r, t, c)
  for y = -r - t, r + t do
    for x = -r - t, r + t do
      local d = math.sqrt(x * x + y * y)
      if d <= r + t * 0.5 and d >= r - t * 0.5 then img:putPixel(cx + x, cy + y, c) end
    end
  end
end

local specs = {
  { name = "player_idle", w = 32, h = 48, frames = 4, draw = function(img, f)
      local bob = (f == 1 or f == 3) and 1 or 0
      rect(img, 7, 18 + bob, 18, 24, CYAN_D)
      rect(img, 11, 8 + bob, 10, 10, CYAN_D)
      rect(img, 12, 10 + bob, 8, 7, BLACK)
      if f ~= 2 then
        rect(img, 13, 12 + bob, 2, 2, CYAN)
        rect(img, 17, 12 + bob, 2, 2, CYAN)
      end
      rect(img, 11, 20 + bob, 10, 2, CYAN)
      rect(img, 9, 36 + bob, 14, 2, CYAN_B)
      rect(img, 3, 24 + bob, 4, 10, CYAN_D)
      rect(img, 25, 24 + bob, 4, 10, CYAN_D)
      rect(img, 28, 16 + (f % 2), 2, 26, GOLD_D)
      rect(img, 27, 14 + (f % 2), 4, 3, GOLD)
      rect(img, 10, 44, 5, 4, BLACK)
      rect(img, 18, 44, 5, 4, BLACK)
    end },
  { name = "enemy_slime", w = 32, h = 32, frames = 4, draw = function(img, f)
      local rx, ry = 12, 10
      if f == 1 or f == 3 then rx, ry = 13, 8 end
      ellipse(img, 16, 17, rx, ry, PURPLE)
      rect(img, 16 - rx + 1, 17, (rx - 1) * 2, ry + 1, PURPLE)
      rect(img, 16 - rx + 4, 26, (rx - 4) * 2, 4, PURPLE_D)
      px(img, 10, 15, BLACK); px(img, 11, 15, BLACK); px(img, 10, 16, BLACK); px(img, 11, 16, BLACK)
      px(img, 20, 15, BLACK); px(img, 21, 15, BLACK); px(img, 20, 16, BLACK); px(img, 21, 16, BLACK)
      rect(img, 9, 10, 3, 2, PURPLE_D)
      px(img, 14, 21, PURPLE_D); px(img, 17, 21, PURPLE_D)
    end },
  { name = "enemy_imp", w = 32, h = 32, frames = 4, draw = function(img, f)
      local hop = (f == 1 or f == 3) and 1 or 0
      -- legs (fixed to the ground)
      rect(img, 11, 25, 4, 5, RED_D); rect(img, 17, 25, 4, 5, RED_D)
      -- arms + torso + head (bob with hop)
      rect(img, 5, 17 + hop, 4, 8, RED); rect(img, 23, 17 + hop, 4, 8, RED)
      ellipse(img, 16, 19 + hop, 8, 8, RED)
      rect(img, 9, 19 + hop, 14, 6, RED)
      rect(img, 11, 6 + hop, 10, 9, RED)
      -- horns
      rect(img, 9, 2 + hop, 2, 5, RED_D); rect(img, 21, 2 + hop, 2, 5, RED_D)
      -- eyes + mouth
      rect(img, 13, 10 + hop, 2, 2, GOLD); rect(img, 17, 10 + hop, 2, 2, GOLD)
      rect(img, 14, 13 + hop, 4, 1, RED_D)
    end },
  { name = "enemy_skeleton", w = 48, h = 48, frames = 4, draw = function(img, f)
      local bob = (f == 1 or f == 3) and 1 or 0
      -- skull
      rect(img, 17, 5 + bob, 14, 12, BONE)
      rect(img, 20, 10 + bob, 3, 4, BLACK); rect(img, 26, 10 + bob, 3, 4, BLACK)
      rect(img, 22, 16 + bob, 5, 1, BLACK)
      -- ribcage
      rect(img, 17, 19 + bob, 14, 13, BONE)
      rect(img, 18, 22 + bob, 12, 1, BONE_D); rect(img, 18, 25 + bob, 12, 1, BONE_D); rect(img, 18, 28 + bob, 12, 1, BONE_D)
      -- arms
      rect(img, 9, 20 - bob, 5, 14, BONE); rect(img, 34, 20 + bob, 5, 14, BONE)
      -- legs + feet
      rect(img, 18, 34, 5, 11, BONE); rect(img, 25, 34, 5, 11, BONE)
      rect(img, 16, 44, 8, 3, BONE_D); rect(img, 24, 44, 8, 3, BONE_D)
      -- pelvis
      rect(img, 18, 32 + bob, 12, 3, BONE)
    end },
  { name = "projectile_bolt", w = 16, h = 16, frames = 2, draw = function(img, f)
      if f == 0 then
        diamond(img, 8, 8, 3, 7, CYAN); diamond(img, 8, 8, 1, 5, WHITE)
      else
        diamond(img, 8, 8, 2, 6, CYAN_B); diamond(img, 8, 8, 1, 3, WHITE)
      end
    end },
  { name = "orbit_blade", w = 16, h = 16, frames = 1, draw = function(img, f)
      diamond(img, 8, 8, 6, 6, CYAN_B)
      diamond(img, 8, 8, 2, 2, WHITE)
      px(img, 8, 1, CYAN); px(img, 8, 14, CYAN); px(img, 1, 8, CYAN); px(img, 14, 8, CYAN)
    end },
  { name = "xp_gem", w = 16, h = 16, frames = 4, draw = function(img, f)
      local rx = (f == 1 or f == 3) and 3 or 4
      diamond(img, 8, 8, rx, 6, GREEN)
      diamond(img, 8, 8, 1, 2, CYAN_B)
    end },
  { name = "tile_floor", w = 16, h = 16, frames = 1, draw = function(img, f)
      rect(img, 0, 0, 16, 16, STONE_M)
      rect(img, 0, 0, 16, 1, STONE_D)
      rect(img, 0, 0, 1, 16, STONE_D)
      rect(img, 8, 1, 1, 7, STONE_D)
      rect(img, 4, 9, 1, 7, STONE_D)
      px(img, 2, 2, STONE_L); px(img, 12, 3, STONE_L); px(img, 7, 11, STONE_L); px(img, 13, 12, STONE_L)
      px(img, 3, 6, MOSS); px(img, 4, 6, MOSS_D); px(img, 14, 6, MOSS); px(img, 10, 14, MOSS)
    end },
  { name = "tile_wall", w = 16, h = 16, frames = 1, draw = function(img, f)
      rect(img, 0, 0, 16, 16, STONE_D)
      rect(img, 0, 0, 16, 3, STONE_L)
      rect(img, 0, 8, 16, 1, BLACK)
      rect(img, 0, 15, 16, 1, BLACK)
      rect(img, 3, 3, 1, 5, BLACK)
      rect(img, 11, 9, 1, 6, BLACK)
      px(img, 6, 4, STONE_M); px(img, 13, 12, STONE_M)
    end },
  { name = "landmark_pillar", w = 16, h = 32, frames = 1, draw = function(img, f)
      rect(img, 2, 26, 12, 5, STONE_L)
      rect(img, 4, 9, 8, 17, STONE_M)
      rect(img, 3, 5, 10, 4, STONE_L)
      rect(img, 4, 0, 8, 4, STONE_L)
      px(img, 7, 13, CYAN); px(img, 8, 15, CYAN); px(img, 7, 18, CYAN); px(img, 8, 21, CYAN)
      px(img, 5, 20, STONE_D); px(img, 10, 12, STONE_D)
    end },
  { name = "landmark_chest", w = 32, h = 32, frames = 2, draw = function(img, f)
      if f == 0 then
        rect(img, 4, 12, 24, 8, GOLD)
        rect(img, 4, 20, 24, 8, GOLD_D)
        rect(img, 14, 12, 4, 16, STONE_D)
        rect(img, 13, 18, 6, 5, CYAN_B)
        rect(img, 4, 19, 24, 1, STONE_D)
        px(img, 7, 15, WHITE)
      else
        rect(img, 4, 6, 24, 3, GOLD_D)
        rect(img, 6, 11, 20, 6, BLACK)
        px(img, 10, 13, GOLD); px(img, 16, 12, GOLD); px(img, 21, 14, GOLD)
        rect(img, 4, 17, 24, 11, GOLD_D)
        rect(img, 4, 17, 24, 1, STONE_D)
        rect(img, 14, 19, 4, 6, STONE_D)
      end
    end },
  { name = "landmark_shrine", w = 32, h = 32, frames = 2, draw = function(img, f)
      diamond(img, 16, 24, 13, 5, STONE_L)
      diamond(img, 16, 23, 10, 3, (f == 0) and CYAN or STONE_M)
      rect(img, 14, 14, 4, 9, STONE_M)
      if f == 0 then
        diamond(img, 16, 8, 5, 5, CYAN_D); diamond(img, 16, 8, 3, 3, CYAN); px(img, 16, 7, CYAN_B)
      else
        diamond(img, 16, 8, 5, 5, STONE_D); diamond(img, 16, 8, 2, 2, STONE_M)
      end
    end },
  { name = "landmark_plaza", w = 96, h = 96, frames = 1, draw = function(img, f)
      disc(img, 48, 48, 46, STONE_M)
      ring(img, 48, 48, 45, 3, CYAN_D)
      ring(img, 48, 48, 32, 2, CYAN_D)
      ring(img, 48, 48, 18, 2, CYAN_D)
      disc(img, 48, 48, 6, CYAN_D)
      for k = 0, 7 do
        local a = k * math.pi / 4
        for r = 20, 30 do
          px(img, 48 + math.floor(math.cos(a) * r + 0.5), 48 + math.floor(math.sin(a) * r + 0.5), CYAN)
        end
      end
    end },
  { name = "indicator_chest", w = 16, h = 16, frames = 1, draw = function(img, f)
      for x = 0, 9 do
        local hh = math.floor(x / 2)
        rect(img, 3 + x, 8 - hh - 1, 1, 2 * hh + 2, GOLD)
      end
      rect(img, 2, 6, 2, 5, GOLD_D)
    end },
  { name = "indicator_shrine", w = 16, h = 16, frames = 1, draw = function(img, f)
      for x = 0, 9 do
        local hh = math.floor(x / 2)
        rect(img, 3 + x, 8 - hh - 1, 1, 2 * hh + 2, CYAN)
      end
      rect(img, 2, 6, 2, 5, CYAN_D)
    end },
}

local names = {}
for _, s in ipairs(specs) do
  local spr = Sprite(s.w, s.h, ColorMode.RGB)
  local layer = spr.layers[1]
  for f = 2, s.frames do
    spr:newEmptyFrame(f)
    spr:newCel(layer, f)
  end
  for f = 1, s.frames do
    s.draw(layer:cel(f).image, f - 1)
  end
  local p = Palette(#PAL)
  for i, col in ipairs(PAL) do p:setColor(i - 1, col) end
  spr:setPalette(p)
  spr.filename = ART .. s.name .. ".aseprite"
  spr:saveAs(ART .. s.name .. ".aseprite")
  names[#names + 1] = string.format("%s %dx%d f=%d", s.name, s.w, s.h, s.frames)
  print("wrote " .. s.name .. " " .. s.w .. "x" .. s.h .. " frames=" .. s.frames)
end