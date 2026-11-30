# Import the os module for filesystem operations.
import os

# Define the constant for the target requirements file path.
RequirementsFilePath = "requirements.txt"
# Define the constant for the backup file path created by the updater.
BackupFilePath = "requirements.txt.backup"
# Define the constant for the safety copy path written before every rollback.
PreRollbackFilePath = "requirements.txt.pre-rollback"


# Define the function to count package entries inside requirements file lines.
def CountPackageEntries(requirementsLines):
  # Initialize the package entry counter to zero.
  packageEntryCount = 0
  # Iterate sequentially through each raw line from the file.
  for singleLine in requirementsLines:
    # Remove leading and trailing whitespace characters from the current line.
    cleanedLine = singleLine.strip()
    # Determine if the current line is empty, a comment, or a pip option such as an index URL.
    if (not cleanedLine or cleanedLine.startswith("#") or cleanedLine.startswith("-")):
      # Skip the remaining logic for this iteration cycle.
      continue
    # Increment the counter for every remaining package entry line.
    packageEntryCount += 1
  # Return the total number of package entry lines.
  return packageEntryCount


# Define the main function to restore the requirements file from the updater backup.
def RollbackRequirements(requirementsFilePath=None, backupFilePath=None):
  # Fall back to the default requirements path when no argument was provided.
  if (requirementsFilePath is None):
    requirementsFilePath = RequirementsFilePath
  # Fall back to the default backup path when no argument was provided.
  if (backupFilePath is None):
    backupFilePath = BackupFilePath
  # Handle the case where the backup file does not exist.
  if (not os.path.isfile(backupFilePath)):
    # Output a console message explaining that the backup file is missing.
    print(f"Backup file not found: {backupFilePath}")
    # Output a console hint explaining how the backup file is normally created.
    print("Run UpdateRequirements.py first so it can create the backup before rolling back.")
    # Return False so programmatic callers can detect the failure.
    return False
  # Read all backup lines into memory to prepare the restore operation.
  with open(backupFilePath, "r") as backupFileObject:
    # Read all existing lines from the backup file.
    backupLines = backupFileObject.readlines()
  # Check whether a current requirements file exists that would be overwritten.
  if (os.path.isfile(requirementsFilePath)):
    # Read the current requirements lines into memory for the safety copy.
    with open(requirementsFilePath, "r") as requirementsFileObject:
      # Read all existing lines from the current requirements file.
      currentLines = requirementsFileObject.readlines()
    # Write a safety copy of the current file so the rollback itself stays reversible.
    with open(PreRollbackFilePath, "w") as preRollbackFileObject:
      # Write the current lines to the pre-rollback safety copy.
      preRollbackFileObject.writelines(currentLines)
    # Output a console message revealing the safety copy path.
    print(f"Safety copy of the current file saved to: {PreRollbackFilePath}")
  else:
    # Output a console message noting that no current file needed a safety copy.
    print(f"No existing {requirementsFilePath} found; restoring directly from the backup.")
  # Overwrite the requirements file with the backup content to complete the rollback.
  with open(requirementsFilePath, "w") as requirementsFileObject:
    # Write the backup lines back to the requirements file.
    requirementsFileObject.writelines(backupLines)
  # Count the package entries restored from the backup file.
  restoredEntryCount = CountPackageEntries(backupLines)
  # Output a console message confirming the completed rollback.
  print(f"Restored {restoredEntryCount} package entries from {backupFilePath} to {requirementsFilePath}.")
  # Return True so programmatic callers can detect the success.
  return True


# Execute the rollback function when the script is run directly.
if __name__ == "__main__":
  # Restore the requirements file from the backup created by the updater.
  RollbackRequirements()
