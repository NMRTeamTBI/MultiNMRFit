from pathlib import Path
import pandas as pd
import nmrglue as ng
import numpy as np
import importlib
import multinmrfit
import logging

# create logger
logger = logging.getLogger(__name__)


class IoHandler():

    def __init__(self):
        pass

    @staticmethod
    def get_models():
        """
        Load signal models.
        :return: dict containing the different model objects, with model.name as keys
        """

        models = {}
        model_dir = Path(multinmrfit.__file__).parent / "models"

        for file in sorted(model_dir.glob("model_*.py")):
            if not file.stem.isidentifier():
                continue
            logger.debug("add model from file '%s'", file.name)
            module = importlib.import_module("multinmrfit.models.{}".format(file.stem))
            model_class = getattr(module, "SignalModel")
            model_name = model_class().name
            logger.debug("model name: %s", model_name)
            models[model_name] = model_class

        return models

    def load_data(self, data, window: tuple = None, rowno: int = None):

        # initialize metadata & load NMR data
        if isinstance(data, pd.DataFrame):
            dataset = {"data_path": None,
                       "dataset": None,
                       "expno": None,
                       "procno": None,
                       "rowno": rowno,
                       "window": window}

            dataset["ppm"], dataset["intensity"] = self.filter_window(data.ppm, data.intensity, window)
        elif isinstance(data, dict):
            dataset = data.copy()
            dataset.setdefault("rowno", rowno)
            dataset["window"] = window
            dataset["ppm"], dataset["intensity"] = self.read_topspin_data(
                dataset["data_path"], dataset["dataset"], dataset["expno"], dataset["procno"], rowno=dataset.get("rowno", None), window=window)
        else:
            raise TypeError("Data must be provided as a dict or a dataframe.")
        return dataset

    @staticmethod
    def read_topspin_data(data_path, dataset, expno, procno, rowno=None, window=None):

        # get complete data path
        full_path = Path(data_path, dataset, str(expno), 'pdata', str(procno))

        # get dimension
        ndim = 1 if rowno is None else 2

        # read processed data
        dic, data = ng.bruker.read_pdata(str(full_path), read_procs=True, read_acqus=False, scale_data=True, all_components=False)

        # extract ppm and intensities
        udic = ng.bruker.guess_udic(dic, data)
        uc_F = ng.fileiobase.uc_from_udic(udic, ndim-1)
        ppm = pd.Series(uc_F.ppm_scale())
        if ndim == 2:
            data = data[int(rowno)]
        intensity = pd.Series(data)

        return IoHandler.filter_window(ppm, intensity, window)

    @staticmethod
    def filter_window(ppm: list, intensity: list, window: tuple = None):

        # Use floating-point, position-aligned data, without mutating callers.
        ppm = pd.Series(np.asarray(ppm, dtype=float))
        intensity = pd.Series(np.asarray(intensity, dtype=float))
        if len(ppm) != len(intensity):
            raise ValueError("Chemical shifts and intensities must have the same length.")
        if not (np.isfinite(ppm).all() and np.isfinite(intensity).all()):
            raise ValueError("Spectral data must contain finite numeric values.")
        if window is not None:
            mask = (ppm >= min(window)) & (ppm <= max(window))
            ppm = ppm[mask]
            intensity = intensity[mask]
        if len(ppm) < 2:
            raise ValueError("The selected spectral window must contain at least two data points.")
        return ppm.reset_index(drop=True), intensity.reset_index(drop=True)

    @staticmethod
    def load_1D_spectrum(data_path, dataset, procno, expno_list):
        ppm_all = []
        data_all = []

        for exp in expno_list:

            # get complete data path
            full_path = Path(data_path, dataset, str(exp), 'pdata', str(procno))

            # read processed data
            try:
                dic, data = ng.bruker.read_pdata(str(full_path), read_procs=True, read_acqus=False, scale_data=True, all_components=False)

                # extract ppm and intensities
                udic = ng.bruker.guess_udic(dic, data)
                uc_F = ng.fileiobase.uc_from_udic(udic, 0)
                ppm = uc_F.ppm_scale()
                ppm_all.append(ppm)
                data_all.append([data][0])
            except Exception as e:
                raise ValueError("An unknown error has occurred when opening spectrum: '{}'. Please check your inputs.".format(e))

        if not data_all:
            raise ValueError("No experiment numbers were selected.")
        try:
            data = np.stack(data_all).astype(float)
            ppm_all = np.stack(ppm_all).astype(float)
        except ValueError as exc:
            raise ValueError("All spectra must have the same length and contain numeric values.") from exc

        return ppm_all, data, expno_list

    @staticmethod
    def load_txt_spectrum(txt_data):
        if not isinstance(txt_data, pd.DataFrame) or "ppm" not in txt_data.columns:
            raise ValueError("Column 'ppm' missing")
        columns = txt_data.columns[txt_data.columns != 'ppm']
        if not len(columns):
            raise ValueError("At least one spectrum column is required.")
        try:
            names = [int(i) for i in columns]
            ppm = txt_data['ppm'].to_numpy(dtype=float)
            data = txt_data.loc[:, columns].to_numpy(dtype=float).T
        except (ValueError, TypeError) as exc:
            raise ValueError("Spectrum columns must have integer names and all data must be numeric.") from exc
        if len(set(names)) != len(names):
            raise ValueError("Spectrum column names must be unique.")
        if len(ppm) < 2 or not (np.isfinite(ppm).all() and np.isfinite(data).all()):
            raise ValueError("Spectral data must contain at least two points and only finite values.")
        ppm_all = np.tile(ppm, (data.shape[0], 1))

        return ppm_all, data, names

    @staticmethod
    def load_2D_spectrum(data_path, dataset, expno, procno):
        """Load 2D NMR spectra.

        Returns:
            list: chemical shift
            list: intensity
        """
        # get complete data path

        full_path = Path(data_path, dataset, str(expno), 'pdata', str(procno))

        # read processed data
        try:
            dic, data = ng.bruker.read_pdata(str(full_path), read_procs=True, read_acqus=False, scale_data=True, all_components=False)
            # extract ppm and intensities
            udic = ng.bruker.guess_udic(dic, data)
            uc_F = ng.fileiobase.uc_from_udic(udic, 1)
            ppm = pd.Series(uc_F.ppm_scale())
            names = list(range(1, data.shape[0]+1))
        except Exception as e:
            raise ValueError("An unknown error has occurred when opening spectrum: '{}'. Please check your inputs.".format(e))

        data = np.array(data)
        ppm_all = np.array([ppm for l in range(data.shape[0])])

        return ppm_all, data, names

    def check_dataset(self):

        if not Path(self.data_path).exists():
            raise ValueError("Directory '{}' does not exist.".format(self.data_path))

        full_path = Path(self.data_path, self.dataset, self.expno, 'pdata', self.procno)

        if not full_path.exists():
            raise ValueError("Directory '{}' does not exist.".format(full_path))
