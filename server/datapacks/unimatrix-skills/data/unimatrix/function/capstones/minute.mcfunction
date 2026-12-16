schedule function unimatrix:capstones/minute 1200t replace
execute as @a[tag=unimatrix.master_smith] at @s if items entity @s weapon.mainhand *[minecraft:damage~{damage:{min:1}}] run item modify entity @s weapon.mainhand unimatrix:capstones/mend
