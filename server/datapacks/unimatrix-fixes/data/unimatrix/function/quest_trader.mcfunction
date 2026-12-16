# Dungeons and Taverns only looks for minecraft:villager; MCA Reborn has its own villagers.
execute at @s as @e[tag=dnt_quest_trader,tag=!trader,distance=..16,limit=1,sort=nearest] run function nova_structures:add_trade
advancement revoke @s only minecraft:give_quest_trader_trade
