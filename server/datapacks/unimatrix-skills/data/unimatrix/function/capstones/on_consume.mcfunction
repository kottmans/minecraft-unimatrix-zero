advancement revoke @s only unimatrix:capstones/consume
execute if entity @s[tag=unimatrix.head_chef] run effect give @s minecraft:absorption 30 0 true
execute if entity @s[tag=unimatrix.glutton] run effect give @s minecraft:regeneration 4 0 true
execute if entity @s[tag=unimatrix.banquet] run effect give @a[distance=..8] minecraft:regeneration 5 0 true
