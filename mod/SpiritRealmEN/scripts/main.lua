-- SpiritRealmEN : traduction à l'affichage (UE4SS v4).
-- Intercepte TextBlock:SetText et remplace le texte chinois AVANT qu'il ne s'affiche.
-- Les données du jeu ne changent pas : la logique continue de comparer ses noms chinois.
--   1. dictionnaire exact (toutes nos traductions)
--   2. texte composé : chaque morceau autour de « · », « ： », « : » traduit séparément
--   3. nom court tout en chinois, absent du dictionnaire : pinyin « Nom Prénom »
-- Les textes encore chinois après coup sont journalisés (MANQUE) pour compléter le dictionnaire.

local DICT = require("dict")   -- clés : empreinte FNV-1a 64 du texte chinois (aucun texte du jeu publié)

local function fnv1a64(s)
    local h = -3750763034362895579         -- 0xcbf29ce484222325 en entier signé
    for i = 1, #s do h = (h ~ s:byte(i)) * 1099511628211 end   -- 0x100000001b3 ; Lua 5.4 : débordement modulo 2^64
    return h
end
local D = setmetatable({}, { __index = function(_, s) return DICT[fnv1a64(s)] end })
local P = require("pinyin")
local seen_miss, misses = {}, 0
local cache = {}

local function has_cjk(s) return s:find("[\228-\233][\128-\191][\128-\191]") ~= nil end

local function chars(s)
    local t = {}
    for _, c in utf8.codes(s) do t[#t + 1] = utf8.char(c) end
    return t
end

local function cap(w) return (w:gsub("^%l", string.upper)) end

local function all_cjk(t)
    for _, c in ipairs(t) do
        local b = c:byte(1)
        if not (#c == 3 and b >= 228 and b <= 233) then return false end
    end
    return true
end

local function romanize(t)
    for _, c in ipairs(t) do if not P.char[c] then return nil end end
    local n, sur = #t, nil
    if n >= 3 and P.surname[t[1] .. t[2]] then sur = 2 elseif P.surname[t[1]] then sur = 1 end
    if sur then
        local s = sur == 2 and P.surname[t[1] .. t[2]] or P.surname[t[1]]
        local g = {}
        for i = sur + 1, n do g[#g + 1] = P.char[t[i]] end
        return cap(s) .. " " .. cap(table.concat(g))
    end
    local w = {}
    for _, c in ipairs(t) do w[#w + 1] = P.char[c] end
    return cap(table.concat(w))
end

local function segment(s)
    if D[s] then return D[s] end
    if not has_cjk(s) then return s end
    local t = chars(s)
    if #t <= 4 and all_cjk(t) then return romanize(t) or s end
    return s
end

local function translate(s)
    local r = cache[s]
    if r then return r end
    r = D[s]
    if not r then
        -- texte composé court (pas une phrase) : traduire chaque suite d'idéogrammes séparément
        local t = chars(s)
        if #t <= 30 and not s:find("，") and not s:find("。") and not s:find("！") and not s:find("？") then
            local out, run = {}, {}
            local function flush()
                if #run > 0 then out[#out + 1] = segment(table.concat(run)); run = {} end
            end
            for _, c in ipairs(t) do
                local b = c:byte(1)
                if #c == 3 and b >= 228 and b <= 233 then run[#run + 1] = c
                else
                    local had_run = #run > 0
                    flush()
                    -- compteur collé à un texte traduit (« 陆离0/1 » -> « Lu Li 0/1 »)
                    if had_run and c:match("^%d$") then out[#out + 1] = " " end
                    if c == "·" then out[#out + 1] = " · " elseif c == "：" then out[#out + 1] = ": " else out[#out + 1] = c end
                end
            end
            flush()
            r = table.concat(out)
        else
            r = s
        end
    end
    cache[s] = r
    if has_cjk(r) and not seen_miss[s] and misses < 3000 then
        seen_miss[s] = true; misses = misses + 1
        print("[SpiritRealmEN] MANQUE " .. s:gsub("\r?\n", " / ") .. "\n")
    end
    return r
end

local ok, err = pcall(function()
    RegisterHook("/Script/UMG.TextBlock:SetText", function(self, InText)
        local okS, s = pcall(function() return InText:get():ToString() end)
        if not okS or not s or not has_cjk(s) then return end
        local r = translate(s)
        if r ~= s then pcall(function() InText:set(FText(r)) end) end
    end)
end)
print("[SpiritRealmEN] traduction à l'affichage : " .. (ok and "active" or ("ÉCHEC " .. tostring(err))) .. "\n")
