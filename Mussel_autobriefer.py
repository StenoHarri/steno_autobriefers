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
import itertools
from concurrent.futures import ProcessPoolExecutor

cwd = os.getcwd()


#Number of outlines sent to each worker at once
#Larger batches reduce multiprocessing overhead
#Smaller batches can improve load balancing
multiprocessing_chunksize = 100


#Number of worker processes
#None automatically uses the available CPU count
number_of_workers = None



def process_outline(item, folding_rules):
    """
    Generate all possible derivatives of one outline.
    """

    working_outline, translated_phrase, original_outline = item

    generated = []

    if folding_rules['drop consonant']:

        for consonant in consonants:

            # Left stick
            # Find all occurrences of /1 followed by a vowel
            for match in re.finditer(rf'/{consonant}(?=[AOEU])', working_outline):
                new_outline = (
                    working_outline[:match.start()] +
                    working_outline[match.end():]
                )

                generated.append(new_outline)

            # Find all occurrences of 1-/
            for match in re.finditer(rf'{consonant}-/', working_outline):
                new_outline = (
                    working_outline[:match.start()] +
                    working_outline[match.end():]
                )

                generated.append(new_outline)

            # Right stick
            # Find all occurrences of vowel 1/
            for match in re.finditer(rf'(?<=[AOEU]){consonant}/', working_outline):
                new_outline = (
                    working_outline[:match.start()] +
                    working_outline[match.end():]
                )

                generated.append(new_outline)

            # Find all occurrences of /-1
            for match in re.finditer(rf'/-{consonant}', working_outline):
                new_outline = (
                    working_outline[:match.start()] +
                    working_outline[match.end():]
                )

                generated.append(new_outline)

    return generated



def dictionary_briefer(dictionary_file, briefed_dictionary = {}, folding_rules ={}, comparison_dictionary = {}, stare_mode=False, force_cap=False):

    #The latest addition overwrites the previous entry at that location
    with (open(dictionary_file, "r", encoding="utf-8")) as temp_dictionary_name:                                        #debug
    #with (open('C:\\Users\\harrry\\AppData\\Local\\plover\\plover\\' + dictionary_file, "r", encoding="utf-8")) as temp_dictionary: #Windows
    #with (open("Library/Application Support/plover/"+ dictionary_file, "r", encoding="utf-8")) as temp_dictionary: #Macintosh
    #with (open(".config/plover/"+ dictionary_file, "r", encoding="utf-8")) as temp_dictionary:                      #Linux

        temp_dictionary = json.load(temp_dictionary_name)
        current_generation = []

        for outline in temp_dictionary:
            translated_phrase = temp_dictionary[outline]


            #This caps stuff if force_cap is on
            if force_cap and (not translated_phrase == ''):
                if translated_phrase[0] == "{":
                    translated_phrase = "{" + translated_phrase[1].upper() + translated_phrase[2:]
                else:
                    translated_phrase = translated_phrase[0].upper() + translated_phrase[1:]

            current_generation.append((
                'X' + str(outline) + 'X',
                translated_phrase,
                outline
            ))

        seen_outlines = set()


        #Process one entire generation at a time
        generation_number = 0
        total_processed = 0

        #Start the worker processes once, rather than restarting them every generation
        with ProcessPoolExecutor(max_workers=number_of_workers) as executor:

            while current_generation:

                next_generation = []
                generation_processed = 0

                print(
                    f"\nGeneration {generation_number}: "
                    f"Processing {len(current_generation):,} outlines",
                    flush=True
                )

                #Phase 1: Generate derivatives in parallel
                #executor.map preserves the original input order,
                #regardless of which worker finishes first.

                results = executor.map(
                    process_outline,
                    current_generation,
                    itertools.repeat(folding_rules),
                    chunksize=multiprocessing_chunksize
                )

                #Phase 2: Accept derivatives sequentially
                #This is where priority is preserved.

                for item, generated in zip(current_generation, results):

                    working_outline, translated_phrase, original_outline = item

                    generation_processed += 1
                    total_processed += 1

                    if generation_processed % 100000 == 0:
                        print(
                            f"{generation_processed:,} / {len(current_generation):,} "
                            f"({generation_processed / len(current_generation) * 100:.1f}%)",
                            flush=True
                        )

                    for new_outline in generated:

                        if new_outline not in seen_outlines:
                            next_generation.append((
                                new_outline,
                                translated_phrase,
                                original_outline
                            ))
                            seen_outlines.add(new_outline)


                    #Add the current outline to the dictionary
                    if make_schwa_use_the_number_key_actually:
                        briefed_outline = str(working_outline.replace("/X","X").replace("X",'').replace('^','#').replace("//","/"))
                    else:
                        briefed_outline = str(working_outline.replace("/X","X").replace("X",'').replace("//","/"))

                    briefed_dictionary[briefed_outline] = translated_phrase


                #Only now move on to the next generation
                current_generation = next_generation
                generation_number += 1

        print(
            f"\nFinished briefing. Total outlines processed: "
            f"{total_processed:,}",
            flush=True
        )

    return briefed_dictionary




def main():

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


if __name__ == "__main__":
    main()
