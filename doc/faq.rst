Frequently asked questions (FAQ)
================================

.. _failed_gui:

I cannot start MultiNMRFit graphical user interface, can you help me?
-------------------------------------------------------------------

The most common cause is a conflicting scientific Python environment.
First activate the environment in which MultiNMRFit was installed and run:

.. code-block:: bash

   python --version
   python -m pip check
   python -m multinmrfit --diagnose
   python -m multinmrfit

If imports fail or pip reports incompatible dependencies, create a new Python
3.12 environment following the installation guide, instead of changing only
NumPy. If you still encounter a problem, open an issue on our
`issue tracker <https://github.com/NMRTeamTBI/MultiNMRFit/issues>`_ with
the complete diagnostic output, operating system, installation commands and
traceback. Remove private paths or experimental data before sharing.

MultiNMRFit supports NumPy 1.26 and NumPy 2.x. A newer NumPy version may
require compatible versions of pandas and SciPy as well. PyArrow versions
requiring NumPy 2 are excluded to keep the NumPy 1.26 installation supported.
The optional `constraints/numpy1.txt` file in the source repository defines
a tested legacy dependency combination for Python 3.12.

If an existing process file cannot be reopened, try the same Python and
dependency versions that created it. Only load trusted pickle files and
retain a backup plus TSV exports.

An error has been raised. What should I do?
-------------------------------------------

The first thing to do is to read the error message which might contain information on how to resolve it. If not, check the FAQ
section (yes, this one) to see if the error has been explained in more depth. If the error persists or if you do not
understand the error, please post it in the "issues" section on `GitHub
<https://github.com/NMRTeamTBI/MultiNMRFit/issues>`_. We will try to respond as quickly as possible to solve your problem.

Which model should I use?
------------------------------------------------------------------

The choice of the model depends on the signal you want to process. We provide a
set of models in MultiNMRFit. If you have a specific signal that is not 
included in the models, you can create your own model. We would be happy to 
include it in the distribution of MultiNMRFit. Please post it in the "issues" section on `GitHub
<https://github.com/NMRTeamTBI/MultiNMRFit/issues>`_.

How can I check if my data has been fitted correctly?
------------------------------------------------------------------

The quality of the fit can be evaluated based on the plots of experimental vs 
simulated data for the best fit, which should be as close as possible.

My spectrum hasn't been correctly fitted. Why?
------------------------------------------------------------------

A possible reason to explain a bad fit is that you did not select the 
right model(s). For instance, if you use a
quartet model (i.e. with intensities 1:3:3:1) to fit a doublet of 
doublet (i.e. with intensities 1:1:1:1), the spectrum will not be fitted correctly.

In some situations, it may also be because some parameters have to be
tweaked to help MultiNMRFit fit the spectrum, which results in
obviously aberrant fits (e.g. with flat spectrum). If
this situation happens, we suggest modifying the initial values of some parameters to obtain 
a simulated spectrum as close as possible to the experimental one, and re-run the fitting. For
more info on the parameters and how they may affect the fitting process,
please refer to section :ref:`parameters`.

If you think the problem is in MultiNMRFit, we would greatly appreciate 
if you could open a new issue on our `issue tracker <https://github
.com/NMRTeamTBI/MultiNMRFit/issues>`_.
   
I have develop a new signal model, can you include it in MultiNMRFit distribution?
--------------------------------------------------------------------------

If you have developed a new signal model, we would be happy to include it in MultiNMRFit! 
Open a new issue on our `issue tracker  <https://github.com/NMRTeamTBI/MultiNMRFit/issues>`_, 
and let's discuss about your model and how we could include it! :)

Examples of how to use MultiNMRFit programmatically can be found in the section :ref:`testing_the_model`, which offers demonstrations on running simulations and flux calculations.

I would like a new feature.
------------------------------------------------------------------

We would be glad to improve MultiNMRFit. Please get in touch with us `here 
<https://github.com/MetaSys-LISBP/multiNMRFit/issues>`_ so we could discuss your problem.
