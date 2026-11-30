# Import the os module for file existence checks.
import os
# Import the re module for regular expression operations.
import re

# Define the constant for the default first requirements file path.
DefaultFirstFilePath = "requirements.txt"
# Define the constant for the default second requirements file path.
DefaultSecondFilePath = "requirements.txt.backup"


# Define the function to normalize a package name according to PEP 503 rules.
def NormalizePackageName(rawPackageName):
  # Collapse runs of hyphens, underscores, and dots into single hyphens.
  collapsedPackageName = re.sub(r"[-_.]+", "-", rawPackageName)
  # Return the collapsed package name in lowercase.
  return collapsedPackageName.lower()


# Define the function to parse a requirements file into normalized package entries.
def ParseRequirementsFile(requirementsFilePath):
  # Initialize an empty dictionary keyed by normalized package names.
  parsedPackagesDictionary = {}
  # Open the requirements file in read mode to access the pinned dependencies.
  with open(requirementsFilePath, "r") as requirementsFileObject:
    # Read all existing lines from the requirements file into memory.
    rawRequirementsLines = requirementsFileObject.readlines()
  # Iterate sequentially through each raw line from the file.
  for singleLine in rawRequirementsLines:
    # Remove leading and trailing whitespace characters from the current line.
    cleanedLine = singleLine.strip()
    # Determine if the current line is empty, a comment, or a pip option such as an index URL.
    if (not cleanedLine or cleanedLine.startswith("#") or cleanedLine.startswith("-")):
      # Skip the remaining logic for this iteration cycle.
      continue
    # Attempt to match a valid package identifier at the start of the line.
    packageMatchObject = re.match(r"^([a-zA-Z0-9._-]+)", cleanedLine)
    # Verify whether the regular expression successfully captured a package name.
    if (packageMatchObject is None):
      # Skip the remaining logic for this iteration cycle.
      continue
    # Extract the matched package identifier string from the regex group.
    displayPackageName = packageMatchObject.group(1)
    # Search for an exact version assignment operator and capture the value.
    currentVersionMatch = re.search(r"==\s*([^\s,;#]+)", cleanedLine)
    # Isolate the pinned version string or fall back to None for unpinned entries.
    pinnedVersionString = currentVersionMatch.group(1) if (currentVersionMatch is not None) else None
    # Record the display name and pinned version keyed by the normalized package name.
    parsedPackagesDictionary[NormalizePackageName(displayPackageName)] = {
      "DisplayName"  : displayPackageName,
      "PinnedVersion": pinnedVersionString
    }
  # Return the parsed dictionary of package entries.
  return parsedPackagesDictionary


# Define the main function to compare two requirements files entry by entry.
def CompareRequirements(firstFilePath=None, secondFilePath=None):
  # Fall back to the default first file path when no argument was provided.
  if (firstFilePath is None):
    firstFilePath = DefaultFirstFilePath
  # Fall back to the default second file path when no argument was provided.
  if (secondFilePath is None):
    secondFilePath = DefaultSecondFilePath
  # Handle the case where the first requirements file does not exist.
  if (not os.path.isfile(firstFilePath)):
    # Output a console message explaining that the first file is missing.
    print(f"First file not found: {firstFilePath}")
    # Return None so programmatic callers can detect the failure.
    return None
  # Handle the case where the second requirements file does not exist.
  if (not os.path.isfile(secondFilePath)):
    # Output a console message explaining that the second file is missing.
    print(f"Second file not found: {secondFilePath}")
    # Return None so programmatic callers can detect the failure.
    return None
  # Parse the first requirements file into normalized package entries.
  firstPackagesDictionary = ParseRequirementsFile(firstFilePath)
  # Parse the second requirements file into normalized package entries.
  secondPackagesDictionary = ParseRequirementsFile(secondFilePath)
  # Initialize the category lists for the comparison report.
  unchangedPackagesList = []
  changedPackagesList = []
  onlyInFirstList = []
  onlyInSecondList = []
  # Iterate over every package from the first file in file order.
  for (normalizedKeyName, firstEntry) in firstPackagesDictionary.items():
    # Check whether the same normalized package also exists in the second file.
    if (normalizedKeyName not in secondPackagesDictionary):
      # Record the display name in the only-in-first category.
      onlyInFirstList.append(firstEntry["DisplayName"])
      # Skip further comparison for this package.
      continue
    # Read the matching entry from the second file.
    secondEntry = secondPackagesDictionary[normalizedKeyName]
    # Compare the pinned versions between the two files.
    if (firstEntry["PinnedVersion"] == secondEntry["PinnedVersion"]):
      # Record the display name in the unchanged category.
      unchangedPackagesList.append(firstEntry["DisplayName"])
    else:
      # Record the display name with both pinned versions in the changed category.
      changedPackagesList.append((firstEntry["DisplayName"], firstEntry["PinnedVersion"], secondEntry["PinnedVersion"]))
  # Collect the packages that appear only in the second file.
  onlyInSecondList = sorted(
    [secondEntry["DisplayName"] for (singleKey, secondEntry) in secondPackagesDictionary.items() if
     (singleKey not in firstPackagesDictionary)],
    key=lambda currentName: currentName.lower()
  )
  # Sort the only-in-first list alphabetically for a stable readable report.
  onlyInFirstList.sort(key=lambda currentName: currentName.lower())
  # Output the comparison report header with both file paths.
  print(f"Requirements comparison report.")
  # Output the label and path of the first file.
  print(f"First file:  {firstFilePath}")
  # Output the label and path of the second file.
  print(f"Second file: {secondFilePath}")
  # Output an empty line to separate the header from the report body.
  print("")
  # Output the changed packages section with its count.
  print(f"[CHANGED] Version pins differ ({len(changedPackagesList)} packages)")
  # Iterate over every changed package record.
  for (packageName, firstVersion, secondVersion) in changedPackagesList:
    # Resolve a readable label for an unpinned version in the first file.
    firstLabel = firstVersion if (firstVersion is not None) else "unpinned"
    # Resolve a readable label for an unpinned version in the second file.
    secondLabel = secondVersion if (secondVersion is not None) else "unpinned"
    # Output the changed package entry with both version labels.
    print(f"  - {packageName}: {firstLabel} ({firstFilePath}) vs {secondLabel} ({secondFilePath})")
  # Output the only-in-first packages section with its count.
  print(f"[ONLY-IN-FIRST] Present only in {firstFilePath} ({len(onlyInFirstList)} packages)")
  # Iterate over every package name found only in the first file.
  for packageName in onlyInFirstList:
    # Output the package name that is missing from the second file.
    print(f"  - {packageName}")
  # Output the only-in-second packages section with its count.
  print(f"[ONLY-IN-SECOND] Present only in {secondFilePath} ({len(onlyInSecondList)} packages)")
  # Iterate over every package name found only in the second file.
  for packageName in onlyInSecondList:
    # Output the package name that is missing from the first file.
    print(f"  - {packageName}")
  # Output the unchanged packages section with its count.
  print(f"[UNCHANGED] Identical pins ({len(unchangedPackagesList)} packages)")
  # Iterate over every unchanged package display name.
  for packageName in unchangedPackagesList:
    # Output the unchanged package entry.
    print(f"  - {packageName}")
  # Output an empty line to separate the report body from the summary.
  print("")
  # Output the final summary line with all category counts.
  print(
    f"Summary: {len(unchangedPackagesList)} unchanged, {len(changedPackagesList)} changed, {len(onlyInFirstList)} only in first, {len(onlyInSecondList)} only in second.")
  # Build the summary dictionary returned to programmatic callers.
  comparisonSummaryDictionary = {
    "Unchanged"   : unchangedPackagesList,
    "Changed"     : changedPackagesList,
    "OnlyInFirst" : onlyInFirstList,
    "OnlyInSecond": onlyInSecondList
  }
  # Return the comparison summary dictionary.
  return comparisonSummaryDictionary


# Execute the comparison function when the script is run directly.
if __name__ == "__main__":
  # Compare the current requirements file against the backup created by the updater.
  CompareRequirements()
