# Import the requests library for handling HTTP communications.
# Import the re module for regular expression operations.
import re
import requests

# Define the constant for the target requirements file path.
RequirementsFilePath = "requirements.txt"
# Define the constant for the PyPI information dictionary key.
PyPiInfoKey = "info"
# Define the constant for the version information dictionary key.
PyPiVersionKey = "version"
# Define the constant for the HTTP request timeout in seconds.
HttpRequestTimeoutSeconds = 30
# Define the constant for the descriptive user agent header sent to PyPI.
HttpRequestUserAgent = "Python-Requirements-Updater/1.1.0 (+https://github.com/HossamBalaha/Python-Requirements-Updater)"


# Define the main function to check and update package requirements while respecting exclusions.
def CheckAndUpdateRequirements(excludedPackagesList=None):
  # Initialize the exclusion sequence as an empty list if no argument was provided.
  if (excludedPackagesList is None):
    excludedPackagesList = []
  # Normalize the exclusion sequence once before the loop for efficient membership testing.
  normalizedExclusionSequence = [currentExclusion.lower() for currentExclusion in excludedPackagesList]
  # Initialize an empty sequence to accumulate processed requirement entries.
  updatedRequirementsLines = []
  # Open the requirements file in read mode to access current dependencies.
  with open(RequirementsFilePath, "r") as requirementsFileObject:
    # Read all existing lines from the requirements file into memory.
    rawRequirementsLines = requirementsFileObject.readlines()
  # Iterate sequentially through each raw line from the file.
  for singleLine in rawRequirementsLines:
    # Remove leading and trailing whitespace characters from the current line.
    cleanedLine = singleLine.strip()
    # Determine if the current line is empty, a comment, or a pip option such as an index URL.
    if (not cleanedLine or cleanedLine.startswith("#") or cleanedLine.startswith("-")):
      # Append the unmodified original line to the results sequence.
      updatedRequirementsLines.append(singleLine)
      # Skip the remaining logic for this iteration cycle.
      continue
    # Attempt to match a valid package identifier at the start of the line.
    packageMatchObject = re.match(r"^([a-zA-Z0-9._-]+)", cleanedLine)
    # Verify whether the regular expression successfully captured a package name.
    if (packageMatchObject is not None):
      # Extract the matched package identifier string from the regex group.
      targetPackageName = packageMatchObject.group(1)
      # Convert the extracted package name to lowercase for case-insensitive comparison.
      normalizedPackageName = targetPackageName.lower()
      # Check if the normalized package name exists within the exclusion sequence.
      if (normalizedPackageName in normalizedExclusionSequence):
        # Append the unmodified original line to bypass the update process for excluded packages.
        updatedRequirementsLines.append(singleLine)
        # Skip the remaining logic for this iteration cycle.
        continue
      # Search for an exact version assignment operator and capture the value.
      currentVersionMatch = re.search(r"==\s*([^\s,;#]+)", cleanedLine)
      # Skip the PyPI lookup entirely when no exact pin exists to avoid wasted network requests.
      if (currentVersionMatch is None):
        # Append the unmodified original line since no exact pin can be compared or upgraded.
        updatedRequirementsLines.append(singleLine)
        # Skip the remaining logic for this iteration cycle.
        continue
      # Isolate the currently pinned version string from the match group.
      installedVersionString = currentVersionMatch.group(1)
      # Construct the official PyPI JSON API endpoint for the identified package.
      packageApiEndpoint = f"https://pypi.org/pypi/{targetPackageName}/json"
      # Initiate a network request block to handle potential connectivity issues.
      try:
        # Send an HTTP GET request to the PyPI API endpoint with a timeout and a descriptive user agent.
        httpApiResponse = requests.get(packageApiEndpoint, timeout=HttpRequestTimeoutSeconds,
                                       headers={"User-Agent": HttpRequestUserAgent})
        # Evaluate the HTTP status code to confirm request success.
        if (httpApiResponse.status_code == 200):
          # Decode the JSON payload from the HTTP response body.
          jsonResponseData = httpApiResponse.json()
          # Navigate to the nested information object using the predefined key.
          packageInfoDict = jsonResponseData[PyPiInfoKey]
          # Retrieve the most recent release version from the metadata.
          latestAvailableVersion = packageInfoDict[PyPiVersionKey]
          # Compare the locally pinned version against the remote latest version.
          if (installedVersionString != latestAvailableVersion):
            # Generate a replacement requirement string with the newer version.
            newRequirementEntry = f"{targetPackageName}=={latestAvailableVersion}\n"
            # Append the upgraded requirement entry to the accumulation sequence.
            updatedRequirementsLines.append(newRequirementEntry)
            # Output a console message indicating the successful package upgrade.
            print(f"Updated {targetPackageName} from {installedVersionString} to {latestAvailableVersion}.")
          else:
            # Retain the original line since the package version is already current.
            updatedRequirementsLines.append(singleLine)
        else:
          # Fallback to the original line when the remote API returns an error status.
          updatedRequirementsLines.append(singleLine)
      except requests.exceptions.RequestException as networkError:
        # Catch and handle any network-related exceptions gracefully.
        updatedRequirementsLines.append(singleLine)
    else:
      # Preserve lines that fail to match a standard package naming convention.
      updatedRequirementsLines.append(singleLine)

  # Create a backup of the original requirements file by writing the unmodified lines to a new file.
  with open(f"{RequirementsFilePath}.backup", "w") as backupFileObject:
    backupFileObject.writelines(rawRequirementsLines)

  # Open the target requirements file in write mode to overwrite existing content.
  with open(RequirementsFilePath, "w") as requirementsFileObject:
    # Write the fully processed and updated requirement list back to the file.
    requirementsFileObject.writelines(updatedRequirementsLines)


# Execute the main function when the script is run directly.
if __name__ == "__main__":
  # Define a list of package names to exclude from the update process.
  packagesToExclude = [
    "keras", "pytorch", "tensorflow",
    "torch", "torchvision", "torchaudio", "tensorboard",
    "numpy"
  ]
  # Call the function to check and update requirements while respecting exclusions.
  CheckAndUpdateRequirements(excludedPackagesList=packagesToExclude)
