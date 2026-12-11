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

-- Libellés anglais déjà écrits dans la sauvegarde : le jeu y stocke le texte affiché au moment de
-- l'adhésion (« Worldly Wanderer » relu dans Freesoul.sav, 08/12). Ils ne repassent plus par le
-- dictionnaire chinois : on les raccourcit ici, sur du texte sans idéogramme.
local EN_FIX = { ["Worldly Wanderer"] = "Wanderer" }
-- Ligne anglaise d'une infobulle, remplacée seulement si elle vaut exactement la clé : l'infobulle d'essence
-- (raffinage d'Origin Qi) écrit l'élément en anglais d'origine, « Gold » pour le Métal (11/12).
local EN_LINE = { ["Gold"] = "Metal" }
local DOTS = { "·", "•" }   -- point médian et puce

-- « Yiqi Sect · Core Disciple » : la colonne Identité tient environ 19 caractères.
-- Au-delà, on serre le point et on retire « Sect » / « Guild » avant lui (« Yiqi·Core Disciple »).
local function fix_en(s)
    local r = s
    for old, new in pairs(EN_FIX) do
        local i, j = r:find(old, 1, true)
        if i then r = r:sub(1, i - 1) .. new .. r:sub(j + 1) end
    end
    if #r > 20 then
        for _, d in ipairs(DOTS) do
            local i, j = r:find("%s*" .. d .. "%s*")
            if i then
                local a, b = r:sub(1, i - 1), r:sub(j + 1)
                a = a:gsub(" Sect$", ""):gsub(" Guild$", "")
                r = a .. "·" .. b
                break
            end
        end
    end
    return r
end

-- ligne avec des nombres ou des mots anglais : « 提供5000点本源灵气 » est cherché comme « 提供#点本源灵气 »,
-- puis chaque # reçoit, dans l'ordre, le morceau retiré (infobulle de raffinage, 09/12)
local SPAN = "[A-Za-z0-9%+%-][A-Za-z0-9%.,%%%+%-/]*"   -- ASCII explicite : %w dépend de la locale et peut couper un idéogramme
local function template(s)
    local parts = {}
    local tpl = s:gsub(SPAN, function(m) parts[#parts + 1] = m; return "#" end)
    if #parts == 0 then return nil end
    local en = D[tpl]
    if not en then return nil end
    local i = 0
    return (en:gsub("#", function() i = i + 1; return parts[i] or "#" end))
end

local translate
local function translate_one(s)
    local r = D[s] or template(s)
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
                    if c == "·" then out[#out + 1] = "·" elseif c == "：" then out[#out + 1] = ": " else out[#out + 1] = c end
                end
            end
            flush()
            r = table.concat(out)
        else
            r = s
        end
    end
    return r
end

translate = function(s)
    local r = cache[s]
    if r then return r end
    if s:find("\n") and not D[s] then   -- infobulle sur plusieurs lignes : ligne par ligne
        local out = {}
        for line in (s .. "\n"):gmatch("(.-)\r?\n") do
            out[#out + 1] = has_cjk(line) and translate_one(line) or EN_LINE[line] or line
        end
        r = table.concat(out, "\n")
    else
        r = translate_one(s)
    end
    r = fix_en(r)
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
        if not okS or not s then return end
        local r
        if has_cjk(s) then r = translate(s) else r = fix_en(s) end
        if r ~= s then pcall(function() InText:set(FText(r)) end) end
    end)
end)

print("[SpiritRealmEN] traduction à l'affichage : " .. (ok and "active" or ("ÉCHEC " .. tostring(err))) .. "\n")

-- infobulles par défaut (boîte claire, police standard) : posées par SetToolTipText, pas par SetText.
-- Accroche séparée : si elle échoue, la traduction des textes continue.
local okT, errT = pcall(function()
    RegisterHook("/Script/UMG.Widget:SetToolTipText", function(self, InText)
        local okS, s = pcall(function() return InText:get():ToString() end)
        if not okS or not s or not has_cjk(s) then return end
        local r = translate(s)
        if r ~= s then pcall(function() InText:set(FText(r)) end) end
    end)
end)
print("[SpiritRealmEN] infobulles : " .. (okT and "actives" or ("ÉCHEC " .. tostring(errT))) .. "\n")
