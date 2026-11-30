# Import the os module for filesystem and path operations.
import os
# Import the re module for pattern matching on file and console output.
import re
# Import the shutil module for temporary directory cleanup.
import shutil
# Import the subprocess module for invoking the toolkit scripts.
import subprocess
# Import the sys module for interpreter resolution and exit codes.
import sys
# Import the tempfile module for isolated test sandboxes.
import tempfile

# Define the constant for the absolute path to the project root directory.
ProjectRootPath = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Define the constant for the interpreter used to run the toolkit scripts.
InterpreterPath = sys.executable
# Define the constant for the list of toolkit script file names under test.
ToolkitScriptNames = [
  "UpdateRequirements.py",
  "ExportInstalledPackages.py",
  "AuditRequirements.py",
  "CompareRequirements.py",
  "RollbackRequirements.py"
]


# Define a helper function to report and accumulate a single check result.
def AccumulateCheck(countersDictionary, checkLabel, checkPassed, failureDetail=""):
  # Resolve the status marker from the boolean check result.
  statusMarker = "PASS" if (checkPassed) else "FAIL"
  # Initialize the printable line with the status marker and the check label.
  printableLine = f"[{statusMarker}] {checkLabel}"
  # Append the failure detail when the check did not pass.
  if (not checkPassed):
    # Append the detail suffix to the printable line.
    printableLine = f"{printableLine} -> {failureDetail}"
  # Print the completed check line to the console.
  print(printableLine)
  # Increment the passed counter when the check passed.
  if (checkPassed):
    countersDictionary["Passed"] += 1
  else:
    countersDictionary["Failed"] += 1


# Define a helper function to create a named sandbox directory.
def MakeSandbox(rootSandboxPath, sandboxName):
  # Construct the absolute path for the named sandbox directory.
  sandboxPath = os.path.join(rootSandboxPath, sandboxName)
  # Create the sandbox directory together with any missing parents.
  os.makedirs(sandboxPath, exist_ok=True)
  # Return the sandbox path to the caller.
  return sandboxPath


# Define a helper function to run a toolkit script inside a sandbox directory.
def RunToolkitScript(scriptFileName, sandboxPath):
  # Construct the absolute path to the toolkit script under test.
  scriptPath = os.path.join(ProjectRootPath, scriptFileName)
  # Execute the script with the sandbox as the working directory.
  completedProcess = subprocess.run(
    [InterpreterPath, scriptPath],
    cwd=sandboxPath,
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace"
  )
  # Return the completed process for output and return code assertions.
  return completedProcess


# Define a helper function to write a text file inside a sandbox directory.
def WriteSandboxFile(sandboxPath, fileName, fileContent):
  # Construct the absolute path of the sandbox file.
  filePath = os.path.join(sandboxPath, fileName)
  # Open the sandbox file in write mode with explicit UTF-8 encoding.
  with open(filePath, "w", encoding="utf-8") as fileObject:
    # Write the provided content to the sandbox file.
    fileObject.write(fileContent)


# Define a helper function to read a text file from a sandbox directory.
def ReadSandboxFile(sandboxPath, fileName):
  # Construct the absolute path of the sandbox file.
  filePath = os.path.join(sandboxPath, fileName)
  # Open the sandbox file in read mode with explicit UTF-8 encoding.
  with open(filePath, "r", encoding="utf-8") as fileObject:
    # Return the full text content of the sandbox file.
    return fileObject.read()


# Define the function verifying that every toolkit script compiles cleanly.
def RunCompileChecks(countersDictionary):
  # Iterate over every toolkit script file name.
  for singleScriptName in ToolkitScriptNames:
    # Construct the absolute path to the toolkit script.
    scriptPath = os.path.join(ProjectRootPath, singleScriptName)
    # Compile the script without executing it to detect syntax errors.
    completedProcess = subprocess.run([InterpreterPath, "-m", "py_compile", scriptPath], capture_output=True, text=True)
    # Report whether the script compiled without errors.
    AccumulateCheck(countersDictionary, f"Compile: {singleScriptName} has no syntax errors.",
                    completedProcess.returncode == 0, completedProcess.stderr.strip())


# Define the function verifying the updater behavior including preserved line classes.
def RunUpdateRequirementsChecks(countersDictionary, rootSandboxPath):
  # Create a dedicated sandbox for the updater subprocess checks.
  updateSandboxPath = MakeSandbox(rootSandboxPath, "UpdateSandbox")
  # Define the fixture requirements content covering every line class.
  originalRequirementsContent = (
    "--extra-index-url https://download.pytorch.org/whl/cu128\n"
    "# A comment line that must survive.\n"
    "requests==2.28.0\n"
    "six==1.0.0\n"
    "keras\n"
    "torch==2.7.1+cu128\n"
    "definitely-not-a-real-package-xyz==1.2.3\n"
  )
  # Write the fixture requirements file into the sandbox.
  WriteSandboxFile(updateSandboxPath, "requirements.txt", originalRequirementsContent)
  # Run the updater script inside the sandbox.
  completedProcess = RunToolkitScript("UpdateRequirements.py", updateSandboxPath)
  # Read the backup file content written by the updater.
  backupContent = ReadSandboxFile(updateSandboxPath, "requirements.txt.backup")
  # Read the updated requirements file content.
  updatedContent = ReadSandboxFile(updateSandboxPath, "requirements.txt")
  # Report whether the updater exited with a zero status code.
  AccumulateCheck(countersDictionary, "UpdateRequirements.py: exits with a zero status code.",
                  completedProcess.returncode == 0, completedProcess.stderr.strip())
  # Report whether the backup file preserved the original content exactly.
  AccumulateCheck(countersDictionary, "UpdateRequirements.py: backup file preserves the original content.",
                  backupContent == originalRequirementsContent, "backup differs from original")
  # Report whether the pip option line survived the update untouched.
  AccumulateCheck(countersDictionary, "UpdateRequirements.py: pip option lines are preserved.",
                  "--extra-index-url https://download.pytorch.org/whl/cu128" in updatedContent, "option line missing")
  # Report whether the comment line survived the update untouched.
  AccumulateCheck(countersDictionary, "UpdateRequirements.py: comment lines are preserved.",
                  "# A comment line that must survive." in updatedContent, "comment line missing")
  # Report whether the unpinned keras entry survived the update untouched.
  AccumulateCheck(countersDictionary, "UpdateRequirements.py: unpinned entries are preserved.",
                  re.search(r"^keras$", updatedContent, re.MULTILINE) is not None, "unpinned keras line changed")
  # Report whether the excluded torch entry survived the update untouched.
  AccumulateCheck(countersDictionary, "UpdateRequirements.py: excluded packages are preserved.",
                  re.search(r"^torch==2\.7\.1\+cu128$", updatedContent, re.MULTILINE) is not None,
                  "excluded torch line changed")
  # Report whether the unknown package entry survived the update untouched.
  AccumulateCheck(countersDictionary, "UpdateRequirements.py: unknown packages are preserved.",
                  re.search(r"^definitely-not-a-real-package-xyz==1\.2\.3$", updatedContent, re.MULTILINE) is not None,
                  "unknown package line changed")
  # Report whether the requests entry still carries a valid exact pin after the run.
  AccumulateCheck(countersDictionary, "UpdateRequirements.py: pinned entries keep a valid exact pin.",
                  re.search(r"^requests==\S+$", updatedContent, re.MULTILINE) is not None, "requests pin missing")
  # Report whether the six entry still carries a valid exact pin after the run.
  AccumulateCheck(countersDictionary, "UpdateRequirements.py: updatable entries keep a valid exact pin.",
                  re.search(r"^six==\S+$", updatedContent, re.MULTILINE) is not None, "six pin missing")


# Define the function verifying the exclusion list through an in-process call.
def RunExclusionChecks(countersDictionary, rootSandboxPath):
  # Create a dedicated sandbox for the in-process exclusion check.
  exclusionSandboxPath = MakeSandbox(rootSandboxPath, "ExclusionSandbox")
  # Write a fixture requirements file with two exact pins.
  WriteSandboxFile(exclusionSandboxPath, "requirements.txt", "requests==2.28.0\nsix==1.0.0\n")
  # Remember the original working directory so it can be restored afterwards.
  originalWorkingDirectory = os.getcwd()
  # Add the project root to the import path so the module can be imported directly.
  sys.path.insert(0, ProjectRootPath)
  try:
    # Switch the working directory to the exclusion sandbox.
    os.chdir(exclusionSandboxPath)
    # Import the updater function directly from the toolkit module.
    from UpdateRequirements import CheckAndUpdateRequirements
    # Run the updater with an exclusion list that protects the pinned requests entry.
    CheckAndUpdateRequirements(excludedPackagesList=["requests"])
    # Read the updated requirements file content.
    updatedContent = ReadSandboxFile(exclusionSandboxPath, "requirements.txt")
    # Report whether the excluded requests pin survived even with network access.
    AccumulateCheck(countersDictionary, "UpdateRequirements.py: exclusion list protects pinned entries in-process.",
                    re.search(r"^requests==2\.28\.0$", updatedContent, re.MULTILINE) is not None,
                    "excluded requests pin was modified")
  except ImportError as importError:
    # Report the missing dependency as a failed check with the import error detail.
    AccumulateCheck(countersDictionary, "UpdateRequirements.py: exclusion list protects pinned entries in-process.",
                    False, f"import failed: {importError}")
  finally:
    # Restore the original working directory regardless of the check outcome.
    os.chdir(originalWorkingDirectory)
    # Remove the project root from the import path to leave a clean state.
    sys.path.remove(ProjectRootPath)


# Define the function verifying the timestamped package snapshot export.
def RunExportInstalledPackagesChecks(countersDictionary, rootSandboxPath):
  # Create a dedicated sandbox for the exporter checks.
  exportSandboxPath = MakeSandbox(rootSandboxPath, "ExportSandbox")
  # Run the exporter script inside the sandbox.
  completedProcess = RunToolkitScript("ExportInstalledPackages.py", exportSandboxPath)
  # Construct the path to the exports directory created by the exporter.
  exportsDirectoryPath = os.path.join(exportSandboxPath, "Exports")
  # Report whether the exporter exited with a zero status code.
  AccumulateCheck(countersDictionary, "ExportInstalledPackages.py: exits with a zero status code.",
                  completedProcess.returncode == 0, completedProcess.stderr.strip())
  # Report whether the exports directory was created.
  AccumulateCheck(countersDictionary, "ExportInstalledPackages.py: creates the Exports directory.",
                  os.path.isdir(exportsDirectoryPath), "Exports directory missing")
  # Collect the exported file names when the exports directory exists.
  exportFileNamesList = os.listdir(exportsDirectoryPath) if (os.path.isdir(exportsDirectoryPath)) else []
  # Filter the exported file names against the expected timestamped pattern.
  matchingFileNamesList = [singleFileName for singleFileName in exportFileNamesList if
                           (re.match(r"InstalledPackages_\d{4}-\d{2}-\d{2}_\d{6}\.txt$", singleFileName) is not None)]
  # Report whether exactly one correctly named timestamped snapshot exists.
  AccumulateCheck(countersDictionary, "ExportInstalledPackages.py: writes one correctly named timestamped file.",
                  len(matchingFileNamesList) == 1, f"found files: {exportFileNamesList}")
  # Read the exported snapshot content when a matching file exists.
  exportContent = ReadSandboxFile(exportsDirectoryPath, matchingFileNamesList[0]) if (
        len(matchingFileNamesList) == 1) else ""
  # Report whether the snapshot starts with the descriptive header comment.
  AccumulateCheck(countersDictionary, "ExportInstalledPackages.py: snapshot starts with a header comment.",
                  exportContent.startswith("# Installed packages snapshot exported by ExportInstalledPackages.py."),
                  "header comment missing")
  # Extract the package entry lines that are neither empty nor comments.
  entryLinesList = [singleLine for singleLine in exportContent.splitlines() if
                    (singleLine and not singleLine.startswith("#"))]
  # Search the header for the recorded package count.
  countMatchObject = re.search(r"# Package count: (\d+)", exportContent)
  # Report whether the header count matches the exported entry count.
  AccumulateCheck(countersDictionary, "ExportInstalledPackages.py: header count matches the exported entries.", (
        countMatchObject is not None and int(countMatchObject.group(1)) == len(entryLinesList) and len(
      entryLinesList) >= 1),
                  f"header={countMatchObject.group(1) if (countMatchObject) else None}, entries={len(entryLinesList)}")
  # Extract the lowercase package names from the exported entry lines.
  exportedNamesList = [singleLine.split("==")[0].lower() for singleLine in entryLinesList]
  # Report whether the exported entries are sorted alphabetically.
  AccumulateCheck(countersDictionary, "ExportInstalledPackages.py: entries are sorted alphabetically.",
                  exportedNamesList == sorted(exportedNamesList), "entries not sorted")
  # Report whether the console output announces the exported file path.
  AccumulateCheck(countersDictionary, "ExportInstalledPackages.py: console output announces the snapshot path.",
                  "Exported package snapshot to:" in completedProcess.stdout, "path message missing from stdout")


# Define the function verifying the environment audit against a requirements file.
def RunAuditRequirementsChecks(countersDictionary, rootSandboxPath):
  # Create a dedicated sandbox for the audit checks.
  auditSandboxPath = MakeSandbox(rootSandboxPath, "AuditSandbox")
  # Run the exporter inside the audit sandbox to discover real installed packages.
  RunToolkitScript("ExportInstalledPackages.py", auditSandboxPath)
  # Construct the path to the exports directory created by the exporter.
  exportsDirectoryPath = os.path.join(auditSandboxPath, "Exports")
  # Collect the exported snapshot file names.
  exportFileNamesList = os.listdir(exportsDirectoryPath) if (os.path.isdir(exportsDirectoryPath)) else []
  # Skip the audit fixture checks when no snapshot could be produced.
  if (len(exportFileNamesList) == 0):
    # Report the missing snapshot as a failed check.
    AccumulateCheck(countersDictionary, "AuditRequirements.py: fixture snapshot available for audit checks.", False,
                    "no exported snapshot found")
    # Return early because the remaining checks depend on the snapshot.
    return
  # Read the exported snapshot content.
  exportContent = ReadSandboxFile(exportsDirectoryPath, exportFileNamesList[0])
  # Extract the package entry lines that are neither empty nor comments.
  entryLinesList = [singleLine for singleLine in exportContent.splitlines() if
                    (singleLine and not singleLine.startswith("#"))]
  # Parse each entry line into a name and version pair.
  entryPairsList = [tuple(singleLine.split("==", 1)) for singleLine in entryLinesList]
  # Select three distinct installed packages where the version differs from the mismatch fixture pin.
  fixturePairsList = []
  # Iterate over every parsed name and version pair.
  for (packageName, packageVersion) in entryPairsList:
    # Stop once three distinct fixture packages have been collected.
    if (len(fixturePairsList) == 3):
      # Leave the collection loop after the third package was gathered.
      break
    # Skip packages whose installed version equals the mismatch fixture pin.
    if (packageVersion == "0.0.1"):
      # Continue with the next package pair.
      continue
    # Record the package pair for the audit fixture.
    fixturePairsList.append((packageName, packageVersion))
  # Report whether three fixture packages could be collected from the environment.
  AccumulateCheck(countersDictionary, "AuditRequirements.py: three installed fixture packages collected.",
                  len(fixturePairsList) == 3, f"collected={len(fixturePairsList)}")
  # Skip the remaining checks when the fixture packages are incomplete.
  if (len(fixturePairsList) != 3):
    # Return early because the audit fixture cannot be built.
    return
  # Unpack the three fixture packages into named variables.
  matchedPackage, matchedVersion = fixturePairsList[0]
  mismatchedPackage, mismatchedVersion = fixturePairsList[1]
  unpinnedPackage, unpinnedVersion = fixturePairsList[2]
  # Define the audit fixture content covering every audit category.
  auditFixtureContent = (
    f"{matchedPackage}=={matchedVersion}\n"
    f"{mismatchedPackage}==0.0.1\n"
    f"{unpinnedPackage}\n"
    "definitely-not-installed-xyz==9.9.9\n"
  )
  # Write the audit fixture requirements file into the sandbox.
  WriteSandboxFile(auditSandboxPath, "requirements.txt", auditFixtureContent)
  # Run the audit script inside the sandbox.
  completedProcess = RunToolkitScript("AuditRequirements.py", auditSandboxPath)
  # Capture the audit console output for the assertions.
  auditOutput = completedProcess.stdout
  # Report whether the audit exited with a zero status code.
  AccumulateCheck(countersDictionary, "AuditRequirements.py: exits with a zero status code.",
                  completedProcess.returncode == 0, completedProcess.stderr.strip())
  # Report whether the matched package appears in the satisfied pins section.
  AccumulateCheck(countersDictionary, "AuditRequirements.py: satisfied exact pins are reported.", (
        f"[OK] Exact pins satisfied" in auditOutput and f"{matchedPackage}=={matchedVersion}" in auditOutput),
                  "matched section missing")
  # Report whether the version mismatch is reported with both version strings.
  AccumulateCheck(countersDictionary, "AuditRequirements.py: version mismatches are reported.", (
        f"[MISMATCH]" in auditOutput and f"{mismatchedPackage}: pinned 0.0.1, installed {mismatchedVersion}" in auditOutput),
                  "mismatch section missing")
  # Report whether the unpinned requirement appears in the unpinned section.
  AccumulateCheck(countersDictionary, "AuditRequirements.py: unpinned requirements are reported.", (
        f"[UNPINNED]" in auditOutput and re.search(rf"^\s+- {re.escape(unpinnedPackage)}$", auditOutput,
                                                   re.MULTILINE) is not None), "unpinned section missing")
  # Report whether the missing package appears in the missing section.
  AccumulateCheck(countersDictionary, "AuditRequirements.py: missing packages are reported.",
                  (f"[MISSING]" in auditOutput and "definitely-not-installed-xyz" in auditOutput),
                  "missing section missing")
  # Report whether the extra installed packages section is present.
  AccumulateCheck(countersDictionary, "AuditRequirements.py: extra packages section is present.",
                  f"[EXTRA]" in auditOutput, "extra section missing")
  # Report whether the summary line contains all five category counts.
  AccumulateCheck(countersDictionary, "AuditRequirements.py: summary line reports every category.",
                  re.search(r"Summary: \d+ matched, \d+ mismatched, \d+ unpinned, \d+ missing, \d+ extra\.",
                            auditOutput) is not None, "summary line missing")
  # Create a dedicated sandbox for the missing file check.
  auditMissingSandboxPath = MakeSandbox(rootSandboxPath, "AuditMissingSandbox")
  # Run the audit script inside the empty sandbox.
  missingFileProcess = RunToolkitScript("AuditRequirements.py", auditMissingSandboxPath)
  # Report whether the missing requirements file triggers a friendly message.
  AccumulateCheck(countersDictionary, "AuditRequirements.py: missing requirements file is reported gracefully.",
                  "Requirements file not found:" in missingFileProcess.stdout, "missing file message absent")


# Define the function verifying the comparison report between two files.
def RunCompareRequirementsChecks(countersDictionary, rootSandboxPath):
  # Create a dedicated sandbox for the comparison checks.
  compareSandboxPath = MakeSandbox(rootSandboxPath, "CompareSandbox")
  # Write the first fixture requirements file with three pinned packages.
  WriteSandboxFile(compareSandboxPath, "requirements.txt", "alpha==1.0.0\nbeta==2.0.0\ngamma==3.0.0\n")
  # Write the second fixture requirements file with overlapping and unique packages.
  WriteSandboxFile(compareSandboxPath, "requirements.txt.backup", "alpha==1.0.0\nbeta==2.5.0\ndelta==4.0.0\n")
  # Run the comparison script inside the sandbox.
  completedProcess = RunToolkitScript("CompareRequirements.py", compareSandboxPath)
  # Capture the comparison console output for the assertions.
  compareOutput = completedProcess.stdout
  # Report whether the comparison exited with a zero status code.
  AccumulateCheck(countersDictionary, "CompareRequirements.py: exits with a zero status code.",
                  completedProcess.returncode == 0, completedProcess.stderr.strip())
  # Report whether the changed package section shows both version pins.
  AccumulateCheck(countersDictionary, "CompareRequirements.py: changed pins are reported with both versions.",
                  ("beta: 2.0.0 (requirements.txt) vs 2.5.0 (requirements.txt.backup)" in compareOutput),
                  "changed entry missing")
  # Report whether the only-in-first section lists the unique first file package.
  AccumulateCheck(countersDictionary, "CompareRequirements.py: only-in-first packages are reported.", (
        f"[ONLY-IN-FIRST]" in compareOutput and re.search(r"^\s+- gamma$", compareOutput, re.MULTILINE) is not None),
                  "only-in-first entry missing")
  # Report whether the only-in-second section lists the unique second file package.
  AccumulateCheck(countersDictionary, "CompareRequirements.py: only-in-second packages are reported.", (
        f"[ONLY-IN-SECOND]" in compareOutput and re.search(r"^\s+- delta$", compareOutput, re.MULTILINE) is not None),
                  "only-in-second entry missing")
  # Report whether the unchanged section lists the identical package.
  AccumulateCheck(countersDictionary, "CompareRequirements.py: unchanged pins are reported.", (
        f"[UNCHANGED] Identical pins (1 packages)" in compareOutput and re.search(r"^\s+- alpha$", compareOutput,
                                                                                  re.MULTILINE) is not None),
                  "unchanged entry missing")
  # Report whether the summary line matches the expected category counts.
  AccumulateCheck(countersDictionary, "CompareRequirements.py: summary line reports every category.",
                  ("Summary: 1 unchanged, 1 changed, 1 only in first, 1 only in second." in compareOutput),
                  "summary line mismatch")
  # Create a dedicated sandbox for the missing second file check.
  compareMissingSandboxPath = MakeSandbox(rootSandboxPath, "CompareMissingSandbox")
  # Write only the first fixture file so the second file is missing.
  WriteSandboxFile(compareMissingSandboxPath, "requirements.txt", "alpha==1.0.0\n")
  # Run the comparison script inside the incomplete sandbox.
  missingFileProcess = RunToolkitScript("CompareRequirements.py", compareMissingSandboxPath)
  # Report whether the missing second file triggers a friendly message.
  AccumulateCheck(countersDictionary, "CompareRequirements.py: missing second file is reported gracefully.",
                  "Second file not found:" in missingFileProcess.stdout, "missing file message absent")


# Define the function verifying the rollback restore from the updater backup.
def RunRollbackRequirementsChecks(countersDictionary, rootSandboxPath):
  # Create a dedicated sandbox for the rollback checks.
  rollbackSandboxPath = MakeSandbox(rootSandboxPath, "RollbackSandbox")
  # Write a modified requirements file representing the post-update state.
  WriteSandboxFile(rollbackSandboxPath, "requirements.txt", "alpha==9.9.9\n")
  # Write the backup file representing the original pre-update state.
  WriteSandboxFile(rollbackSandboxPath, "requirements.txt.backup", "alpha==1.0.0\nbeta==2.0.0\n")
  # Run the rollback script inside the sandbox.
  completedProcess = RunToolkitScript("RollbackRequirements.py", rollbackSandboxPath)
  # Read the restored requirements file content.
  restoredContent = ReadSandboxFile(rollbackSandboxPath, "requirements.txt")
  # Read the pre-rollback safety copy content.
  preRollbackContent = ReadSandboxFile(rollbackSandboxPath, "requirements.txt.pre-rollback")
  # Report whether the rollback exited with a zero status code.
  AccumulateCheck(countersDictionary, "RollbackRequirements.py: exits with a zero status code.",
                  completedProcess.returncode == 0, completedProcess.stderr.strip())
  # Report whether the requirements file was restored to the backup content.
  AccumulateCheck(countersDictionary, "RollbackRequirements.py: restores the backup content.",
                  restoredContent == "alpha==1.0.0\nbeta==2.0.0\n", "restored content mismatch")
  # Report whether the pre-rollback safety copy captured the overwritten state.
  AccumulateCheck(countersDictionary, "RollbackRequirements.py: writes a safety copy before overwriting.",
                  preRollbackContent == "alpha==9.9.9\n", "safety copy content mismatch")
  # Report whether the console output confirms the restored package count.
  AccumulateCheck(countersDictionary, "RollbackRequirements.py: console output confirms the restored entries.",
                  "Restored 2 package entries" in completedProcess.stdout, "restore message missing")
  # Create a dedicated sandbox for the missing backup check.
  rollbackMissingSandboxPath = MakeSandbox(rootSandboxPath, "RollbackMissingSandbox")
  # Write only the requirements file so the backup is missing.
  WriteSandboxFile(rollbackMissingSandboxPath, "requirements.txt", "alpha==9.9.9\n")
  # Run the rollback script inside the incomplete sandbox.
  missingBackupProcess = RunToolkitScript("RollbackRequirements.py", rollbackMissingSandboxPath)
  # Report whether the missing backup triggers a friendly message.
  AccumulateCheck(countersDictionary, "RollbackRequirements.py: missing backup is reported gracefully.", (
        "Backup file not found:" in missingBackupProcess.stdout and "Run UpdateRequirements.py first" in missingBackupProcess.stdout),
                  "missing backup message absent")


# Define the main function running the complete smoke test suite.
def RunAllTests():
  # Print a header line describing the test run.
  print("Running Python Requirements Updater smoke tests...")
  # Initialize the counters dictionary tracking passed and failed checks.
  countersDictionary = {"Passed": 0, "Failed": 0}
  # Create an isolated temporary root directory for all test sandboxes.
  rootSandboxPath = tempfile.mkdtemp(prefix="RequirementsToolkitSmoke_")
  try:
    # Run the compile checks for every toolkit script.
    RunCompileChecks(countersDictionary)
    # Run the updater checks covering preserved line classes.
    RunUpdateRequirementsChecks(countersDictionary, rootSandboxPath)
    # Run the exclusion checks through an in-process updater call.
    RunExclusionChecks(countersDictionary, rootSandboxPath)
    # Run the exporter checks for the timestamped snapshot feature.
    RunExportInstalledPackagesChecks(countersDictionary, rootSandboxPath)
    # Run the audit checks against a dynamically built fixture.
    RunAuditRequirementsChecks(countersDictionary, rootSandboxPath)
    # Run the comparison checks between two fixture files.
    RunCompareRequirementsChecks(countersDictionary, rootSandboxPath)
    # Run the rollback checks for the restore feature.
    RunRollbackRequirementsChecks(countersDictionary, rootSandboxPath)
  finally:
    # Remove the temporary sandbox tree regardless of the test outcome.
    shutil.rmtree(rootSandboxPath, ignore_errors=True)
  # Print the final summary line with both counters.
  print(f"Smoke tests finished: {countersDictionary['Passed']} passed, {countersDictionary['Failed']} failed.")
  # Return True only when every check passed.
  return countersDictionary["Failed"] == 0


# Execute the smoke test suite when the script is run directly.
if __name__ == "__main__":
  # Run the full smoke test suite and capture the overall result.
  allTestsPassed = RunAllTests()
  # Exit with a zero status code only when every check passed.
  sys.exit(0 if (allTestsPassed) else 1)
