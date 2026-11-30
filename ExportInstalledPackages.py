# Import the datetime class for timestamp generation.
# Import the os module for filesystem operations.
import os
# Import the platform module for reporting the exporting environment.
import platform
# Import the re module for package name normalization.
import re
from datetime import datetime
# Import the metadata module for enumerating installed package distributions.
from importlib import metadata

# Define the constant for the default export directory name.
DefaultExportDirectoryName = "Exports"
# Define the constant for the exported file name prefix.
ExportFilePrefix = "InstalledPackages"
# Define the constant for the timestamp format used in exported file names.
ExportTimestampFormat = "%Y-%m-%d_%H%M%S"


# Define the function to normalize a package name according to PEP 503 rules.
def NormalizePackageName(rawPackageName):
  # Collapse runs of hyphens, underscores, and dots into single hyphens.
  collapsedPackageName = re.sub(r"[-_.]+", "-", rawPackageName)
  # Return the collapsed package name in lowercase.
  return collapsedPackageName.lower()


# Define the function to gather the installed packages with their versions.
def GatherInstalledPackages():
  # Initialize an empty dictionary keyed by normalized package names to deduplicate entries.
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
    # Record the display name and version pair keyed by the normalized package name.
    installedPackagesDictionary[NormalizePackageName(packageName)] = (packageName, packageVersion)
  # Convert the dictionary values into a list sorted alphabetically by package name.
  installedPackagesList = sorted(installedPackagesDictionary.values(), key=lambda currentPair: currentPair[0].lower())
  # Return the sorted list of installed package name and version pairs.
  return installedPackagesList


# Define the function to export the installed packages to a timestamped file.
def ExportInstalledPackages(outputDirectory=None):
  # Fall back to the default export directory when no argument was provided.
  if (outputDirectory is None):
    outputDirectory = DefaultExportDirectoryName
  # Gather the sorted list of installed packages with their versions.
  installedPackagesList = GatherInstalledPackages()
  # Capture the current local time once for consistent naming and headers.
  exportMoment = datetime.now()
  # Generate the timestamp string used in the exported file name.
  exportTimestamp = exportMoment.strftime(ExportTimestampFormat)
  # Construct the exported file name from the prefix and the timestamp.
  exportFileName = f"{ExportFilePrefix}_{exportTimestamp}.txt"
  # Construct the full export file path by joining the directory and the file name.
  exportFilePath = os.path.join(outputDirectory, exportFileName)
  # Create the export directory together with any missing parents when it does not exist.
  os.makedirs(outputDirectory, exist_ok=True)
  # Open the export file in write mode to record the package snapshot.
  with open(exportFilePath, "w") as exportFileObject:
    # Write a header comment describing the snapshot origin.
    exportFileObject.write("# Installed packages snapshot exported by ExportInstalledPackages.py.\n")
    # Write a header comment recording the generation timestamp.
    exportFileObject.write(f"# Generated: {exportMoment.strftime('%Y-%m-%d %H:%M:%S')}\n")
    # Write a header comment recording the Python version used for the export.
    exportFileObject.write(f"# Python: {platform.python_version()}\n")
    # Write a header comment recording the total package count.
    exportFileObject.write(f"# Package count: {len(installedPackagesList)}\n")
    # Write an empty line to separate the header from the package entries.
    exportFileObject.write("\n")
    # Iterate over every gathered package name and version pair.
    for (packageName, packageVersion) in installedPackagesList:
      # Write the package entry in the canonical requirements file format.
      exportFileObject.write(f"{packageName}=={packageVersion}\n")
  # Output a console message confirming the number of gathered packages.
  print(f"Gathered {len(installedPackagesList)} installed packages.")
  # Output a console message revealing the exported snapshot file path.
  print(f"Exported package snapshot to: {exportFilePath}")
  # Return the exported file path for programmatic callers.
  return exportFilePath


# Execute the export function when the script is run directly.
if __name__ == "__main__":
  # Export the currently installed packages to a timestamped file.
  ExportInstalledPackages()
