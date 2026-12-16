schedule function unimatrix:capstones/slow 100t replace
execute as @a[tag=unimatrix.spelunker] at @s if predicate unimatrix:capstones/dark_cave run effect give @s minecraft:night_vision 18 0 true
execute as @a[tag=unimatrix.beastmaster] at @s run effect give @e[type=#unimatrix:pets,distance=..16] minecraft:regeneration 6 0 true
