@ Due to the way mks4agb (Nintendo's tool) works, key split table labels can
@ appear before the actual start of the key split table data. If you look at
@ the first keysplit table (keysplit_piano), you'll notice it's offset backwards
@ by 36 bytes. This is because the key split tables don't map instruments
@ for the entire note range (0-127)--they only map subsets, and the upper
@ and lower ranges aren't necessarily 0 or 127.
@
@ For example if a key split table maps an note range of 10-20, then the key
@ split table label will be offset 10 bytes before the actual key split data
@ begins. Therefore, the notes naturally map to the key split table without
@ any extra offset calculation.

keysplit piano, 36
	split 0, 55
	split 1, 70
	split 2, 91
	split 3, 108

keysplit strings, 36
	split 0, 69
	split 1, 81
	split 2, 108

keysplit trumpet, 36
	split 0, 66
	split 1, 84
	split 2, 108

keysplit tuba, 24
	split 0, 42
	split 1, 108

keysplit french_horn, 36
	split 0, 66
	split 1, 108

@ Plastic Ox: HGSS Champion battle (Lance)
keysplit hg_disgt
	split 0, 47
	split 1, 60
	split 2, 72
	split 3, 128

keysplit hg_synbass
	split 0, 43
	split 1, 128

keysplit hg_strings
	split 0, 65
	split 1, 74
	split 2, 83
	split 3, 128

keysplit hg_harp
	split 0, 55
	split 1, 67
	split 2, 128

keysplit hg_timpani
	split 0, 55
	split 1, 67
	split 2, 128

keysplit hg_trumpet
	split 0, 65
	split 1, 74
	split 2, 128

keysplit hg_french_horn
	split 0, 53
	split 1, 62
	split 2, 128

keysplit hg_orch_hit
	split 0, 67
	split 1, 76
	split 2, 82
	split 3, 128

@ Plastic Ox: hg_legend (pokehns-expansion HGSS)
keysplit hg_legend_1
	split 0, 44
	split 1, 56
	split 2, 68
	split 3, 80
	split 4, 128

keysplit hg_legend_2
	split 0, 44
	split 1, 56
	split 2, 68
	split 3, 128

keysplit hg_legend_3
	split 0, 56
	split 1, 128

keysplit hg_legend_4
	split 0, 68
	split 1, 128

keysplit hg_legend_5
	split 0, 66
	split 1, 75
	split 2, 128

keysplit hg_legend_6
	split 0, 72
	split 1, 128

keysplit hg_legend_7
	split 0, 68
	split 1, 128

keysplit hg_legend_8
	split 0, 68
	split 1, 80
	split 2, 128

keysplit hg_legend_9
	split 0, 56
	split 1, 68
	split 2, 128

keysplit hg_legend_10
	split 0, 56
	split 1, 68
	split 2, 128

keysplit hg_legend_11
	split 0, 53
	split 1, 61
	split 2, 70
	split 3, 128

keysplit hg_legend_12
	split 0, 48
	split 1, 61
	split 2, 73
	split 3, 128

keysplit hg_legend_13
	split 0, 48
	split 1, 61
	split 2, 73
	split 3, 128

keysplit hg_legend_14
	split 0, 46
	split 1, 128

keysplit hg_legend_15
	split 0, 54
	split 1, 128

keysplit hg_legend_16
	split 0, 44
	split 1, 128

keysplit hg_legend_17
	split 0, 66
	split 1, 75
	split 2, 84
	split 3, 128

keysplit hg_legend_18
	split 0, 49
	split 1, 58
	split 2, 128

keysplit hg_legend_19
	split 0, 49
	split 1, 58
	split 2, 66
	split 3, 75
	split 4, 128

keysplit hg_legend_20
	split 0, 56
	split 1, 68
	split 2, 128

keysplit hg_legend_21
	split 0, 56
	split 1, 68
	split 2, 128

keysplit hg_legend_22
	split 0, 66
	split 1, 75
	split 2, 128

keysplit hg_legend_23
	split 0, 49
	split 1, 58
	split 2, 128

keysplit hg_legend_24
	split 0, 61
	split 1, 66
	split 2, 128

keysplit hg_legend_25
	split 0, 54
	split 1, 63
	split 2, 128

keysplit hg_legend_26
	split 0, 70
	split 1, 77
	split 2, 128

keysplit hg_legend_27
	split 0, 61
	split 1, 70
	split 2, 128

keysplit hg_legend_28
	split 0, 66
	split 1, 75
	split 2, 82
	split 3, 128

keysplit hg_legend_29
	split 0, 46
	split 1, 54
	split 2, 128

keysplit hg_legend_30
	split 0, 68
	split 1, 77
	split 2, 83
	split 3, 128

keysplit hg_legend_31
	split 0, 58
	split 1, 68
	split 2, 128

keysplit hg_legend_32
	split 0, 49
	split 1, 128

keysplit hg_legend_33
	split 0, 56
	split 1, 65
	split 2, 128

@ Plastic Ox: hg_gym (pokehns-expansion HGSS)
keysplit hg_gym_1
	split 0, 44
	split 1, 56
	split 2, 68
	split 3, 80
	split 4, 128

keysplit hg_gym_2
	split 0, 66
	split 1, 75
	split 2, 128

keysplit hg_gym_3
	split 0, 48
	split 1, 61
	split 2, 73
	split 3, 128

keysplit hg_gym_4
	split 0, 44
	split 1, 128

keysplit hg_gym_5
	split 0, 66
	split 1, 75
	split 2, 84
	split 3, 128

keysplit hg_gym_6
	split 0, 68
	split 1, 77
	split 2, 83
	split 3, 128
