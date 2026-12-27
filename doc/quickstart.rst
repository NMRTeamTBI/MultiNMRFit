..  _Quick start:

Quick start
********************************************************************************


Installation
------------------------------------------------

MultiNMRFit 2.1.6 requires Python 3.10–3.14. We recommend Python 3.12
in a fresh environment, rather than modifying the Python environment used
by other scientific software.

With Miniconda or Anaconda, open a terminal (Anaconda Prompt on Windows):

.. code-block:: bash

  conda create -n multinmrfit python=3.12 pip
  conda activate multinmrfit
  python -m pip install --upgrade pip
  python -m pip install multinmrfit

Alternatively, create a standard Python virtual environment with
:samp:`python -m venv .venv` and activate it (on Windows,
:samp:`.venv\Scripts\activate.bat` in Command Prompt; on macOS/Linux,
:samp:`source .venv/bin/activate`). Run the pip commands above within that
environment.

To install from a downloaded source repository, open a terminal in its root
directory and run :samp:`python -m pip install .` in the fresh environment.
To update a published release, use :samp:`python -m pip install --upgrade multinmrfit`.
Do not mix packages from unrelated environments.

For troubleshooting, run:

.. code-block:: bash

  python -m pip check
  python -m multinmrfit --diagnose

This reports installed versions and verifies imports without launching the GUI.
See the :ref:`failed_gui` FAQ if an error persists.

Usage
------------------------------------------------

Graphical User Interface
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

To start the Graphical User Interface, type in a terminal (Windows: *Anaconda Prompt*):

.. code-block:: bash

  nmrfit

Alternatively use :samp:`python -m multinmrfit` to launch it with the active Python environment.

The MultiNMRFit window will open. If the window fails to open, have a look at our
:ref:`dedicated troubleshooting procedure <failed_gui>` to solve the problem.

.. image:: _static/interface.jpg
  :scale: 60%

The main processing steps can be performed via the menu on the left side bar:

* **Inputs & Outputs**: information required to load the data to process and export results (type of data, input and output directories, etc)
* **Process spectra**: process one or several signal(s) of specific spectra
* **Process from reference**: process a serie of spectra as done on a given spectrum (used as reference)
* **Results visualisation**: view and export processing results

Details on MultiNMRFit usage can be found in the :ref:`tutorial` section.

.. note:: The process is continuously and automatically saved as a pickle file in the output folder. To reopen the current processing state, just reopen this file by clicking on "Load a processing file - Browse files" on the side bar at the left.

.. warning:: Only load pickle files from a trusted source. Python pickles are not guaranteed to be portable across dependency versions. Always keep original files and export TSV results.

.. warning:: MultiNMRFit silently overwrites (results and processing) files if they already exist. So take care to copy your results elsewhere or to change the output path and/or filename if you want to protect them from overwriting.

Library
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

MultiNMRFit is also available as a library (a Python module) that you can import directly in your Python
scripts:

.. code-block:: python

  import multinmrfit

.. seealso::  Have a look at our :ref:`API <Library documentation>` if you are interested in this feature.
