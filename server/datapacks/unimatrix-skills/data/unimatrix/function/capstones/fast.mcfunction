schedule function unimatrix:capstones/fast 10t replace
scoreboard players remove @a[scores={um.undying=1..}] um.undying 1
scoreboard players remove @a[scores={um.void=1..}] um.void 1
execute as @a[tag=unimatrix.undying,scores={um.health=1..6}] at @s unless score @s um.undying matches 1.. run function unimatrix:capstones/undying
execute as @a[tag=unimatrix.berserker,scores={um.health=1..10}] at @s run effect give @s minecraft:strength 2 0 true
execute as @a[tag=unimatrix.feast,scores={um.food=18..}] at @s run effect give @s minecraft:haste 2 0 true
execute as @a[tag=unimatrix.sea_king] at @s if predicate unimatrix:capstones/in_water run effect give @s minecraft:dolphins_grace 2 0 true
execute as @a[tag=unimatrix.merfolk] at @s if predicate unimatrix:capstones/in_water run effect give @s minecraft:water_breathing 3 0 true
execute as @a[tag=unimatrix.leviathan] at @s if predicate unimatrix:capstones/in_water run effect give @s minecraft:resistance 2 0 true
execute as @a[tag=unimatrix.tunneller] at @s if predicate unimatrix:capstones/underground if items entity @s weapon.mainhand #minecraft:pickaxes run effect give @s minecraft:haste 2 0 true
execute as @a[tag=unimatrix.feller] at @s if items entity @s weapon.mainhand #minecraft:axes run effect give @s minecraft:haste 2 0 true
execute as @a[tag=unimatrix.excavator] at @s if items entity @s weapon.mainhand #minecraft:shovels run effect give @s minecraft:haste 2 0 true
execute as @a[tag=unimatrix.canopy_runner] at @s if predicate unimatrix:capstones/gliding run effect give @s minecraft:slow_falling 1 0 true
execute as @a[tag=unimatrix.phantom] at @s if predicate unimatrix:capstones/sneaking run effect give @s minecraft:invisibility 2 0 true
execute as @a[tag=unimatrix.globetrotter] at @s if predicate unimatrix:capstones/open_sky_by_day run effect give @s minecraft:speed 2 0 true
execute as @a[tag=unimatrix.cavalier] on vehicle run effect give @s minecraft:speed 2 0 true
execute as @a[tag=unimatrix.conqueror] at @s if dimension minecraft:the_nether run effect give @s minecraft:resistance 2 0 true
execute as @a[tag=unimatrix.conqueror] at @s if dimension minecraft:the_end run effect give @s minecraft:resistance 2 0 true
execute as @a[tag=unimatrix.starfarer] at @s if dimension minecraft:the_end if predicate unimatrix:capstones/in_the_void unless score @s um.void matches 1.. run function unimatrix:capstones/starfarer
execute as @a[tag=unimatrix.evergreen] at @s run effect clear @s minecraft:poison
execute as @a[tag=unimatrix.evergreen] at @s run effect clear @s minecraft:hunger
execute as @a[tag=unimatrix.ironblood] at @s run effect clear @s minecraft:wither
execute as @a[tag=unimatrix.ironblood] at @s run effect clear @s minecraft:weakness
execute as @a unless entity @s[tag=unimatrix.master_farmer] run attribute @s puffish_attributes:fortune modifier remove unimatrix:hoe
execute as @a[tag=unimatrix.master_farmer] at @s unless items entity @s weapon.mainhand #minecraft:hoes run attribute @s puffish_attributes:fortune modifier remove unimatrix:hoe
execute as @a[tag=unimatrix.master_farmer] at @s if items entity @s weapon.mainhand #minecraft:hoes run attribute @s puffish_attributes:fortune modifier add unimatrix:hoe 1 add_value
