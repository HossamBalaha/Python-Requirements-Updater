# Import the metadata module for enumerating installed package distributions.
# Import the os module for file existence checks.
import os
# Import the re module for regular expression operations.
import re
from importlib import metadata

# Define the constant for the audited requirements file path.
RequirementsFilePath = "requirements.txt"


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
  # Initialize an empty list of ignored lines such as comments, blanks, and pip options.
  ignoredLinesList = []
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
      # Record the ignored line so callers can inspect what was skipped.
      ignoredLinesList.append(cleanedLine)
      # Skip the remaining logic for this iteration cycle.
      continue
    # Attempt to match a valid package identifier at the start of the line.
    packageMatchObject = re.match(r"^([a-zA-Z0-9._-]+)", cleanedLine)
    # Verify whether the regular expression successfully captured a package name.
    if (packageMatchObject is None):
      # Record the unparsable line so callers can inspect what was skipped.
      ignoredLinesList.append(cleanedLine)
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
  # Return the parsed dictionary and the ignored lines for further processing.
  return parsedPackagesDictionary, ignoredLinesList


# Define the function to gather installed packages as a normalized dictionary.
def GatherInstalledPackages():
  # Initialize an empty dictionary keyed by normalized package names.
  installedPackagesDictionary = {}
  # Iterate over every distribution installed in the current environment.
  for singleDistribution in metadata.distributions():
    # Wrap metadata access in a guard block to survive corrupted distributions.
    try:
      # Extract the display package name from the distribution metadata.
      packageName = singleDistribution.metadata["Name"]
      # Extract the installed version string from the distribution metadata.
      packageVersion = singleDistribution.version
    # Catch any exception raised while reading broken distribution metadata.
    except Exception:
      # Skip the corrupted distribution and continue with the next entry.
      continue
    # Skip malformed distributions that lack a name or a version.
    if (packageName is None or packageVersion is None):
      # Continue to the next distribution without recording the incomplete entry.
      continue
    # Record the display name and installed version keyed by the normalized package name.
    installedPackagesDictionary[NormalizePackageName(packageName)] = (packageName, packageVersion)
  # Return the dictionary of installed packages visible to the current interpreter.
  return installedPackagesDictionary


# Define the main function to audit a requirements file against the installed environment.
def AuditRequirements(requirementsFilePath=None):
  # Fall back to the default requirements path when no argument was provided.
  if (requirementsFilePath is None):
    requirementsFilePath = RequirementsFilePath
  # Handle the case where the audited requirements file does not exist.
  if (not os.path.isfile(requirementsFilePath)):
    # Output a console message explaining that the requirements file is missing.
    print(f"Requirements file not found: {requirementsFilePath}")
    # Return None so programmatic callers can detect the failure.
    return None
  # Parse the requirements file into normalized package entries and ignored lines.
  requiredPackagesDictionary, ignoredLinesList = ParseRequirementsFile(requirementsFilePath)
  # Gather the installed packages keyed by normalized names.
  installedPackagesDictionary = GatherInstalledPackages()
  # Initialize the category lists for the audit report.
  matchedPackagesList = []
  mismatchedPackagesList = []
  missingPackagesList = []
  unpinnedPackagesList = []
  # Iterate over every required package in file order.
  for (normalizedKeyName, packageEntry) in requiredPackagesDictionary.items():
    # Check whether the required package is installed in the environment.
    if (normalizedKeyName not in installedPackagesDictionary):
      # Record the display name in the missing packages category.
      missingPackagesList.append(packageEntry["DisplayName"])
      # Skip further comparison for this package.
      continue
    # Read the version string installed in the current environment.
    installedVersionString = installedPackagesDictionary[normalizedKeyName][1]
    # Check whether the requirement line pins an exact version.
    if (packageEntry["PinnedVersion"] is None):
      # Record the display name in the unpinned category since no comparison is possible.
      unpinnedPackagesList.append(packageEntry["DisplayName"])
      # Skip further comparison for this package.
      continue
    # Compare the pinned version against the installed version.
    if (packageEntry["PinnedVersion"] == installedVersionString):
      # Record the display name and matching version in the matched category.
      matchedPackagesList.append((packageEntry["DisplayName"], installedVersionString))
    else:
      # Record the display name with both versions in the mismatched category.
      mismatchedPackagesList.append(
        (packageEntry["DisplayName"], packageEntry["PinnedVersion"], installedVersionString))
  # Collect the installed packages that are absent from the requirements file.
  extraPackagesList = sorted(
    [singlePair for (singleKey, singlePair) in installedPackagesDictionary.items() if
     (singleKey not in requiredPackagesDictionary)],
    key=lambda currentPair: currentPair[0].lower()
  )
  # Output the audit report header with the audited file path.
  print(f"Requirements audit report for: {requirementsFilePath}")
  # Output an empty line to separate the header from the report body.
  print("")
  # Output the matched packages section with its count.
  print(f"[OK] Exact pins satisfied ({len(matchedPackagesList)} packages)")
  # Iterate over every matched package and version pair.
  for (packageName, packageVersion) in matchedPackagesList:
    # Output the matched package entry with its verified version.
    print(f"  - {packageName}=={packageVersion}")
  # Output the mismatched packages section with its count.
  print(f"[MISMATCH] Installed versions differ from pins ({len(mismatchedPackagesList)} packages)")
  # Iterate over every mismatched package record.
  for (packageName, pinnedVersion, installedVersion) in mismatchedPackagesList:
    # Output the mismatched package entry with both version strings.
    print(f"  - {packageName}: pinned {pinnedVersion}, installed {installedVersion}")
  # Output the unpinned packages section with its count.
  print(f"[UNPINNED] Requirements without exact pins ({len(unpinnedPackagesList)} packages)")
  # Iterate over every unpinned package display name.
  for packageName in unpinnedPackagesList:
    # Output the unpinned package entry.
    print(f"  - {packageName}")
  # Output the missing packages section with its count.
  print(f"[MISSING] Required but not installed ({len(missingPackagesList)} packages)")
  # Iterate over every missing package display name.
  for packageName in missingPackagesList:
    # Output the missing package entry.
    print(f"  - {packageName}")
  # Output the extra packages section with its count.
  print(f"[EXTRA] Installed but not listed ({len(extraPackagesList)} packages)")
  # Iterate over every extra package name and version pair.
  for (packageName, packageVersion) in extraPackagesList:
    # Output the extra package entry with its installed version.
    print(f"  - {packageName}=={packageVersion}")
  # Output an empty line to separate the report body from the summary.
  print("")
  # Output the final summary line with all category counts.
  print(
    f"Summary: {len(matchedPackagesList)} matched, {len(mismatchedPackagesList)} mismatched, {len(unpinnedPackagesList)} unpinned, {len(missingPackagesList)} missing, {len(extraPackagesList)} extra.")
  # Build the summary dictionary returned to programmatic callers.
  auditSummaryDictionary = {
    "Matched"   : matchedPackagesList,
    "Mismatched": mismatchedPackagesList,
    "Unpinned"  : unpinnedPackagesList,
    "Missing"   : missingPackagesList,
    "Extra"     : extraPackagesList
  }
  # Return the audit summary dictionary.
  return auditSummaryDictionary


# Execute the audit function when the script is run directly.
if __name__ == "__main__":
  # Audit the requirements file against the currently installed environment.
  AuditRequirements()
