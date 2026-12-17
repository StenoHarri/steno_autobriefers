"""
Autobriefer
Read your current dictionary outlines and apply regex rules and output an autobriefed dictionary.json
"""

#1 is read them all, 500 is read one in every 500. Purely visual so you have something to watch while running, as requested by @Field
stare_mode = 500


make_schwa_use_the_number_key_actually = False

folding_rules = {

    #example
    'ph → TP-'       : False,
    'numberkey_capping' : False,

    'drop consonant'        : True,

}

include_input_dictionaries = False


#The last dictionary, overwrites the previous dictionary
list_of_dictionaries = [#Lowest priority
                        "Mussel_Power_base_british_generated"] #Highest priority



#You don't have to look any further


consonants = [ # Perhaps I order this based on preference. For instance 1 = R, and R is easy to drop in non-rhotic accents. prerogative -> perogative 
    '1', '1l', '1r', '1L', '1R',
    '2', '2l', '2r', '2L', '2R',
    '3', '3l', '3r', '3L', '3R',
    '4', '4l', '4r', '4L', '4R',
    '5', '5l', '5r', '5L', '5R',
    '6', '6l', '6r', '6L', '6R',
    '7', '7l', '7r', '7L', '7R',
    '8', '8l', '8r', '8L', '8R',
]



LONGEST_KEY = 4

import re
import json
import os
cwd = os.getcwd()



def dictionary_briefer(dictionary_file, briefed_dictionary = {}, folding_rules ={}, comparison_dictionary = {}, stare_mode=False, force_cap=False):
    #The latest addition overwrites the previous entry at that location
    with (open(dictionary_file, "r", encoding="utf-8")) as temp_dictionary_name:                                        #debug
    #with (open('C:\\Users\\harrry\\AppData\\Local\\plover\\plover\\' + dictionary_file, "r", encoding="utf-8")) as temp_dictionary: #Windows
    #with (open("Library/Application Support/plover/"+ dictionary_file, "r", encoding="utf-8")) as temp_dictionary: #Macintosh
    #with (open(".config/plover/"+ dictionary_file, "r", encoding="utf-8")) as temp_dictionary:                      #Linux
        temp_dictionary = json.load(temp_dictionary_name)
        stare_number=0
        for outline in temp_dictionary:
            translated_phrase = temp_dictionary[outline]

            
            #This caps stuff if force_cap is on
            if force_cap and (not translated_phrase == ''):
                if translated_phrase[0] == "{":
                    translated_phrase = "{" + translated_phrase[1].upper() + translated_phrase[2:]
                else:
                    translated_phrase = translated_phrase[0].upper() + translated_phrase[1:]

            


            """
            Here, it's these following 'if' statements you want to change
            Stroke is something like "1/1/2O8L"
            Outline is something like "rerecord"
            """

            unchecked_outlines_to_add = ['X' + str(outline) + 'X']
            checked_outlines_to_add = []
            while unchecked_outlines_to_add:
                working_outline =  unchecked_outlines_to_add.pop()


                #Example using the old WSI layout, just to help me visualise how it works
                if folding_rules['ph → TP-']:
                    #TP*→ TP
                    if "ph" in translated_phrase.lower():
                        match = re.fullmatch(r'(.*[\/X]#?\+?\^?S?)TP([WHRAO]*)\*(.*)', working_outline)
                        if match:
                            unchecked_outlines_to_add.append(match[1] + "TP" + match[2] + match[3])

                if folding_rules['drop consonant']:

                    # Left stick first

                    for consonant in consonants:

                        # Find all occurrences of /1 followed by a vowel
                        for match in re.finditer(rf'/{consonant}(?=[AOEU])', working_outline):
                            unchecked_outlines_to_add.append(
                                working_outline[:match.start()] +
                                working_outline[match.end():]
                            )

                        # Find all occurrences of 1-/
                        for match in re.finditer(rf'{consonant}-/', working_outline):
                            unchecked_outlines_to_add.append(
                                working_outline[:match.start()] +
                                working_outline[match.end():]
                            )

                checked_outlines_to_add.append(working_outline)
                ###########check for duplicates
                unchecked_outlines_to_add =  list(set(unchecked_outlines_to_add) - set(checked_outlines_to_add))



            for checked_outline_to_add in checked_outlines_to_add:

                    if make_schwa_use_the_number_key_actually:
                        briefed_outline = str(checked_outline_to_add.replace("/X","X").replace("X",'').replace('^','#').replace("//","/"))
                    else:
                        briefed_outline = str(checked_outline_to_add.replace("/X","X").replace("X",'').replace("//","/"))
                    


                    if not briefed_outline in comparison_dictionary and not '##' in briefed_outline:
                        briefed_dictionary[briefed_outline] = translated_phrase
                        
                        if stare_mode:
                            if not stare_number % stare_mode:

                                #print(translated_phrase+'\t'+outline+'\tinto '+briefed_outline)

                                print(f"{translated_phrase:<25} {outline:<25} into\t"+briefed_outline)
                            stare_number+=1




    return briefed_dictionary




briefed_dictionary = {}
reverse_lookup_dictionary = {}

#Send everything just to squish
comparison_dictionary = {}

print('Writing comparison dictionary')
for dictionary in list_of_dictionaries:
    with (open(dictionary+'.json', "r", encoding="utf-8")) as temp_dictionary:
        comparison_dictionary.update(json.load(temp_dictionary))



if folding_rules['numberkey_capping']:
    print('Writing capped up dictionary')
    for dictionary in list_of_dictionaries:
        with (open(dictionary+'.json', "r", encoding="utf-8")) as temp_dictionary:
            uncapped_dictionary = (json.load(temp_dictionary))
            for entry in uncapped_dictionary:
                briefed_dictionary[('#'+entry).replace('##','#')] = uncapped_dictionary[entry].capitalize()


if include_input_dictionaries:
    briefed_dictionary = comparison_dictionary

if make_schwa_use_the_number_key_actually:
    outlines_to_delete=[]
    for outline in briefed_dictionary:
        if "^" in outline:
            outlines_to_delete.append(outline)
    for outline in outlines_to_delete:
        del briefed_dictionary[outline]

#Send everything through normally
for dictionary in list_of_dictionaries:
    print('\n\ncurrently briefing '+dictionary)
    briefed_dictionary = dictionary_briefer(dictionary + ".json", briefed_dictionary, folding_rules, comparison_dictionary, stare_mode)

if folding_rules['numberkey_capping']:
    print('Capping the new briefs')
    for dictionary in list_of_dictionaries:
        with (open(dictionary+'.json', "r", encoding="utf-8")) as temp_dictionary:
            uncapped_dictionary = (json.load(temp_dictionary))
            for entry in uncapped_dictionary:
                if not entry.startswith('#'):
                    briefed_dictionary['#'+entry] = uncapped_dictionary[entry].capitalize()


#reverse_dictionary = {translated_phrase:outline for outline,translated_phrase in briefed_dictionary.items()} 

#briefed_dictionary['-PG'] = str(len(briefed_dictionary))


def lookup(strokes):

    outline = "/".join(strokes)

    return briefed_dictionary[outline]

with open("autobriefed.json", "w") as outfile:
    json.dump(briefed_dictionary, outfile, indent=0)
