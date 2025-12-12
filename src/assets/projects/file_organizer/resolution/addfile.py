import argparse
import os
from pathlib import Path
import shutil
import csv


def main():
    parser = argparse.ArgumentParser(
        description= "Move a file from the ‘files’ folder to the appropriate subfolder based on its type, as determined by its extension."
    )

    parser.add_argument('file_name', type = str, help="Please select a file from the list and input its name using the following format 'name.extension' (e.g. 'trump.jpeg').",
                        choices = sorted([file_name for file_name in os.listdir(Path('./files')) if (Path('./files') / file_name).is_file()]))
    # The 'choices' argument of the add_argument function provides a list of only the files present in the 'files' folder that the user can input via the command line.
    
    args = parser.parse_args()
    move_file(args.file_name)


def move_file(input_file):

    file_type_dict = {

    'doc' :  ('.txt', '.odt'),  # Text documents
    'audio' : ('.mp3'),         # Audio files
    'image' : ('.png', '.jpg', '.jpeg') # Image files
    
    }


    def get_type(file):
        """"
        Given a file, this function returns its type (document, audio, or image) using its extension defined within the file_type_dict dictionary to map its category.

        Args:
            file (Path): Path to the file.

        Raises:
            ValueError: If the file has an unknown extension, a ValueError is raised.

        Returns:
            str: One of the following file types: 'doc', 'audio', 'image'.

        Notes:
            Supported file extensions are: .txt, .odt, .mp3, .png, .jpg, .jpeg.
        """
        extension = file.suffix
        
        for key, value in file_type_dict.items():
            if extension in value:
                return key
                        
        raise ValueError
    

    columns = ['name','type','size(B)']

    if not Path('recap.csv').is_file():
        mode = 'w'
        write_header = True
    else:
        mode = 'a'
        write_header = False
    
    with open('recap.csv', mode, newline='') as outputFile:
        outputDictWriter = csv.DictWriter(outputFile, columns)
        if write_header:
            outputDictWriter.writeheader() #  Without this line the final CSV file wouldn't have the headers.

        try :
            file_name = Path(input_file)  # così mi risparmio di cambiare ogni file_name successivo con args.file_name
            # Given a file, the exact subfolder based on its extension is created, if it hasn't been already created.
            new_dir = get_type(file_name)
            dst_fldr = Path('./files') / Path(new_dir)
            if not (dst_fldr).is_dir():
                (dst_fldr).mkdir()

            # Informations about the scanned file are displayed.
            print(f"\n{file_name.stem} type:{get_type(file_name)} size:{os.path.getsize(Path('./files') / file_name)}B")

            # Verify the existence of the file in the destination folder. If it exists, the user has two choices: abort the transfer and retain the file in its original location or proceed with the move by assigning a new name.
            if (dst_fldr / file_name).is_file(): # It is executed when there is a duplicate in the destination folder.

                while True: # It prompts the user to enter a number until it matches the accepted input, which is either 1 or 2.
                    choice = int(input(f"{file_name} file already exists in the folder {dst_fldr}.\nChoose:\nOption 1 ==> Discontinue the file transfer process.\nOption 2 ==> Rename the file and continue with the file transfer process.\nPlease, enter 1 or 2:\t"))
                    if choice == 1:
                        # Code to skip the file move
                        print(f'Selected option {choice}: file {file_name} not moved.')
                        break # It breaks the while loop because an accepted input has been entered.
                    elif choice == 2:
                        # Code for moving and renaming the file.
                        copy_finished = False # The copy status is initialized as incomplete. 
                        copy_counter = 0 # # The copy counter is currently set to zero, indicating that no copies of the specific file have been found in the destination folder.

                        while not copy_finished: # The while loop determines the name under which the file will be moved. It is specifically used to determine the numerical suffix (enclosed in parentheses) that will be added when renaming the file during the move.
                            # Try original name at first, add (counter) for next tries.
                            if copy_counter == 0:
                                dst_file = file_name
                            else:
                                dst_file = f"{file_name.stem}({copy_counter}){file_name.suffix}"
                            # If file exists, increment counter in file name and try again.
                            if (dst_fldr/dst_file).is_file():
                                copy_counter += 1
                                continue

                            # Move the file (with the correct counter) to the new destination
                            shutil.move(Path('./files') / file_name, dst_fldr/dst_file)
                            print(f'Selected option {choice}: file {file_name} renamed and moved as {Path(dst_file)}.')
                            # I keep track of the moved files in a recap.csv
                            outputDictWriter.writerow({'name': Path(dst_file).stem, 'type': get_type(Path(dst_file)), 'size(B)': os.path.getsize(dst_fldr / dst_file)}) # Record items moved, then with the name changed
                            # quit while loop
                            copy_finished = True
                        break # It breaks the while loop because an accepted input has been entered.
                    else:
                        print("Invalid input. Please enter either 1 or 2.") # The while loop will be repeated because an incorrect input has been entered.

            else: # It is executed when there is no duplicate in the destination folder.
                outputDictWriter.writerow({'name': file_name.stem, 'type': get_type(file_name), 'size(B)': os.path.getsize(Path('./files') / file_name)})
                shutil.move(Path('./files') / file_name, (Path('./files') / Path(new_dir)))
                    
                
        except ValueError:  # Files with unsupported extensions will be displayed to the user, along with the list of file extensions supported by the program.
            
            print(f"\nThe {file_name.suffix} extension of the file {file_name} is not supported. The program did not move {file_name} to any subfolder.")
            print('Supported file types and extensions:')
            for x, y in file_type_dict.items():
                print(f'Type: {x}   Extension: {y}')
             

if __name__ == '__main__':
    main()