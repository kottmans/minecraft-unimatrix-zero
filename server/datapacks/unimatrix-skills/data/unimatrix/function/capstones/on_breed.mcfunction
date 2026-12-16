advancement revoke @s only unimatrix:capstones/breed
execute if entity @s[tag=unimatrix.rancher] run tag @s add unimatrix.bred
execute if entity @s[tag=unimatrix.rancher] run schedule function unimatrix:capstones/bred 5t replace
