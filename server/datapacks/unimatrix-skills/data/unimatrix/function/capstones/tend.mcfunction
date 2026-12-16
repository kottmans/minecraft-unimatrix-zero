scoreboard players set @s um.age 0
execute store result score @s um.age run data get entity @s Age
execute if score @s um.age matches 3001.. run data modify entity @s Age set value 3000
execute if score @s um.age matches ..-12001 run data modify entity @s Age set value -12000
