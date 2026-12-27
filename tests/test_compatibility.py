"""Regression tests for the compatibility/stability patch."""
import pickle
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest

from multinmrfit.base.io import IoHandler
from multinmrfit.base.process import Process
from multinmrfit.base.spectrum import Spectrum
from multinmrfit.models.model_singlet import SignalModel
from multinmrfit import __main__ as launcher


@pytest.fixture
def dataset(tmp_path):
    ppm = np.linspace(1.2, 0.8, 801)
    intensity = SignalModel.simulate([1.0, 1000.0, 0.005, 0.5], ppm)
    return dict(analysis_type='txt data', data_path=None, dataset=None,
                expno=None, procno=None,
                txt_data=pd.DataFrame({'ppm': ppm, '1': intensity,
                                       '2': intensity * 0.9}),
                output_res_path=str(tmp_path), output_res_folder='results',
                output_filename='fit')


@pytest.fixture
def fitted(dataset):
    process = Process(dataset)
    process.current_spectrum.edited_peak_table.loc[:, 'cID'] = 'S'
    assert process.model_cluster_assignment()['S']['models'] == ['singlet']
    process.create_signals({'S': {'model': 'singlet'}}, offset={})
    process.current_spectrum.fit()
    process.add_region()
    return process


def test_trapezoid_does_not_change_numpy():
    # A straight line has an exact trapezoidal area of 2. Its reverse is -2.
    spec = Spectrum(pd.DataFrame({'ppm': [0, 1, 2], 'intensity': [0, 1, 2]}))
    assert spec.integrate_full_spectrum() == pytest.approx(2)
    spec = Spectrum(pd.DataFrame({'ppm': [2, 1, 0], 'intensity': [2, 1, 0]}))
    assert spec.integrate_full_spectrum() == pytest.approx(-2)
    if np.__version__.startswith('1.'):
        assert not hasattr(np, 'trapezoid')
    if tuple(map(int, np.__version__.split('.')[:2])) >= (2, 4):
        assert not hasattr(np, 'trapz')


def test_models_discover_and_integrate():
    models = IoHandler.get_models()
    assert {'singlet', 'doublet', 'triplet', 'quartet', 'doublet of doublet'} <= models.keys()
    ppm = np.linspace(-1, 3, 5001)
    for cls in models.values():
        model = cls()
        params = model.set_default_params()['ini'].tolist()
        values = model.simulate(params, ppm)
        assert np.isfinite(values).all()
        expected = np.sum((values[1:] + values[:-1]) * np.diff(ppm) / 2)
        assert model.integrate(params, ppm) == pytest.approx(expected)


def test_peak_picking_and_empty_result(dataset):
    process = Process(dataset)
    spec = process.current_spectrum
    assert len(spec.peak_picking(100.0)) == 1
    assert spec.peak_picking(100.0).ppm.iloc[0] == pytest.approx(1.0)
    assert spec.peak_picking(2000.0).empty
    process.update_pp_threshold(np.float32(100))
    assert type(spec.peakpicking_threshold) is float
    process.update_pp_threshold(np.int64(100))
    with pytest.raises(ValueError):
        process.update_pp_threshold(np.nan)
    with patch('multinmrfit.base.spectrum.ng.peakpick.pick', side_effect=RuntimeError('test')):
        with pytest.raises(RuntimeError, match='test'):
            spec.peak_picking(100.0)


def test_window_no_mutation_and_alignment():
    x = pd.Series([3, 2, 1], index=[10, 11, 12])
    y = pd.Series([4, 5, 6], index=[20, 21, 22])
    a, b = IoHandler.filter_window(x, y, (2, 1))
    assert a.tolist() == [2, 1]
    assert b.tolist() == [5, 6]
    assert x.index.tolist() == [10, 11, 12]
    assert y.index.tolist() == [20, 21, 22]
    with pytest.raises(ValueError, match='at least two'):
        IoHandler.filter_window(x, y, (10, 11))


@pytest.mark.parametrize('ascending', [True, False])
def test_row_names_and_axis_order(dataset, ascending):
    df = dataset['txt_data']
    df.insert(2, '9', 0)
    if ascending:
        dataset['txt_data'] = df.iloc[::-1].reset_index(drop=True)
    p = Process(dataset)
    assert p.names == [1, 2]
    p.set_current_spectrum(2, None)
    assert p.current_spectrum.intensity.max() == pytest.approx(900)
    assert p.current_spectrum.ppm_limits == pytest.approx((0.8, 1.2))


@pytest.mark.parametrize('data', [
    pd.DataFrame({'x': [0, 1], '1': [1, 2]}),
    pd.DataFrame({'ppm': [0, 1]}),
    pd.DataFrame({'ppm': [0, 1], 'wrong': [1, 2]}),
    pd.DataFrame({'ppm': [0, 1], '1': [np.nan, 2]}),
    pd.DataFrame({'ppm': [0, 1], '1': ['bad', 2]}),
])
def test_invalid_text(data):
    with pytest.raises(ValueError):
        IoHandler.load_txt_spectrum(data)


def test_zero_dataset(dataset):
    dataset['txt_data'].loc[:, ['1', '2']] = 0.0
    with pytest.raises(ValueError, match='non-zero'):
        Process(dataset)


def test_fitting_and_exports(fitted):
    process = fitted
    spec = process.current_spectrum
    params = spec.params.set_index('par')['opt']
    assert params['x0'] == pytest.approx(1, abs=1e-4)
    assert params['intensity'] == pytest.approx(1000, rel=0.01)
    assert params['lw'] == pytest.approx(0.005, rel=0.02)
    assert params['gl'] == pytest.approx(0.5, abs=0.03)
    assert np.isfinite(spec.params['opt_sd']).all()
    assert spec.params.loc[spec.params.signal_id == 'S', 'integral'].gt(0).all()
    assert len(spec.plot(ini=True, fit=True, colored_area=True).data) >= 4
    region = spec.region
    process.fit_from_ref(2, region, 1, update_cnstr_wd=spec.cnstr_wd.copy())
    assert process.results[2][region].params.set_index('par').loc['intensity', 'opt'] == pytest.approx(900, rel=0.02)
    process.consolidate_results()
    assert set(process.consolidated_results.rowno) == {1, 2}
    assert len(process.plot('S', 'integral').data) == 1
    process.save_process_to_file()
    process.save_consolidated_results()
    process.save_spetrum_data(1, region, 'spectrum')
    out = Path(process.output_res_path, 'results')
    recovered = pd.read_pickle(out / 'fit.pkl')
    assert recovered.names == [1, 2]
    pd.testing.assert_frame_equal(recovered.consolidated_results, process.consolidated_results)
    assert (out / 'fit.txt').is_file()
    assert (out / 'spectrum.txt').is_file()


def test_save_failure_retains_previous_file(dataset):
    process = Process(dataset)
    process.save_process_to_file()
    output = Path(process.output_res_path, 'results', 'fit.pkl')
    previous = output.read_bytes()
    with patch('multinmrfit.base.process.os.replace', side_effect=PermissionError('locked')):
        with pytest.raises(ValueError, match='Could not save'):
            process.save_process_to_file()
    assert output.read_bytes() == previous
    assert not list(output.parent.glob('*.tmp'))


def test_launch_and_diagnostics(capsys):
    assert launcher.main(['--diagnose']) == 0
    assert 'Signal models:' in capsys.readouterr().out
    from types import SimpleNamespace
    import sys
    with patch.object(launcher, 'Thread'), patch.object(launcher, 'run', return_value=SimpleNamespace(returncode=17)) as execute:
        assert launcher.main(['--server.port', '8502']) == 17
    command = execute.call_args.args[0]
    assert command[:4] == [sys.executable, '-m', 'streamlit', 'run']
    assert command[-2:] == ['--server.port', '8502']


def test_gui_pages(dataset, fitted, monkeypatch, tmp_path):
    """Execute the actual Streamlit scripts in-process, without a browser."""
    from streamlit.testing.v1 import AppTest
    from multinmrfit import _paths
    import multinmrfit

    monkeypatch.setattr(_paths, 'defaults_path', lambda: tmp_path / 'preferences.pkl')
    monkeypatch.setattr(_paths, 'version_cache_path', lambda: tmp_path / 'version.txt')
    ui = Path(multinmrfit.__file__).parent / 'ui'
    inputs = AppTest.from_file(str(ui / '01_Inputs_&_Outputs.py'), default_timeout=30).run()
    assert not inputs.exception
    for page in sorted((ui / 'pages').glob('*.py')):
        for process in [None, fitted]:
            app = AppTest.from_file(str(page), default_timeout=30)
            app.session_state['Object_Space'] = {'process': process, 'consolidate': True}
            app.run()
            assert not app.exception, (page.name, [e.message for e in app.exception])


def test_integer_bruker_paths_and_shapes(monkeypatch, tmp_path):
    from multinmrfit.base import io
    calls = []
    data = np.arange(10, dtype=float)
    def read(path, **kwargs):
        calls.append(Path(path))
        return {}, data
    class Axis:
        def ppm_scale(self):
            return np.linspace(1, 0, 10)
    monkeypatch.setattr(io.ng.bruker, 'read_pdata', read)
    monkeypatch.setattr(io.ng.bruker, 'guess_udic', lambda dic, data: {})
    monkeypatch.setattr(io.ng.fileiobase, 'uc_from_udic', lambda dic, dim: Axis())
    ppm, y = IoHandler.read_topspin_data(tmp_path, 'data', 1, 2)
    assert calls[-1] == tmp_path / 'data' / '1' / 'pdata' / '2'
    assert len(ppm) == len(y) == 10
    ppm, y, names = IoHandler.load_1D_spectrum(tmp_path, 'data', 2, [1, 3])
    assert y.shape == ppm.shape == (2, 10)
    assert names == [1, 3]
    data = np.vstack([data, data])
    ppm, y, names = IoHandler.load_2D_spectrum(tmp_path, 'data', 1, 2)
    assert y.shape == ppm.shape == (2, 10)
    assert names == [1, 2]


def test_real_synthetic_bruker_data(tmp_path):
    """Write actual Bruker-format procs/1r/2rr files using nmrglue."""
    import nmrglue as ng

    def procs(size):
        return {'_coreheader': ['##TITLE= synthetic', '##JCAMPDX= 5.0'],
                '_comments': [], 'SI': size, 'XDIM': size, 'BYTORDP': 0,
                'DTYPP': 0, 'NC_proc': 0, 'SF': 500., 'SW_p': 1000.,
                'OFFSET': 2., 'AXNUC': '1H', 'MC2': 0}

    intensity = np.arange(128, dtype=float)
    for exp, array in [(1, intensity), (3, intensity * 2)]:
        ng.bruker.write_pdata(str(tmp_path / 'data with spaces' / str(exp)),
                             {'procs': procs(128)}, array, scale_data=True,
                             write_procs=True, pdata_folder=1, big=False, isfloat=False)
    ppm, y = IoHandler.read_topspin_data(tmp_path, 'data with spaces', 1, 1)
    np.testing.assert_array_equal(y, intensity)
    assert ppm.iloc[0] == pytest.approx(2)
    assert ppm.iloc[-1] == pytest.approx(2 / 128)
    ppm, y, names = IoHandler.load_1D_spectrum(tmp_path, 'data with spaces', 1, [1, 3])
    np.testing.assert_array_equal(y, np.vstack([intensity, intensity * 2]))
    assert names == [1, 3]
    data = np.vstack([intensity, intensity * 2, intensity * 3, intensity * 4])
    ng.bruker.write_pdata(str(tmp_path / 'data with spaces' / '2'),
                         {'procs': procs(128), 'proc2s': procs(4)}, data,
                         scale_data=True, write_procs=True, pdata_folder=1,
                         big=False, isfloat=False)
    ppm, y, names = IoHandler.load_2D_spectrum(tmp_path, 'data with spaces', 2, 1)
    np.testing.assert_array_equal(y, data)
    assert names == [1, 2, 3, 4]
    ppm, y = IoHandler.read_topspin_data(tmp_path, 'data with spaces', 2, 1, rowno=1)
    np.testing.assert_array_equal(y, intensity * 2)


def test_differential_evolution():
    ppm = np.linspace(0.95, 1.05, 101)
    y = SignalModel.simulate([1., 1000., 0.005, 0.5], ppm)
    sp = Spectrum(pd.DataFrame({'ppm': ppm, 'intensity': y}))
    s = {'model': 'singlet', 'par': {
        'x0': {'ini': 1., 'lb': 0.999, 'ub': 1.001},
        'intensity': {'ini': 970., 'lb': 900., 'ub': 1100.},
        'lw': {'ini': .0045, 'lb': .004, 'ub': .006},
        'gl': {'ini': .45, 'lb': .4, 'ub': .6},
    }}
    sp.build_model({'S': s}, IoHandler.get_models())
    sp.fit(method='differential_evolution')
    assert sp.fit_results.fun < 1e-5
    assert sp.params.set_index('par').loc['intensity', 'opt'] == pytest.approx(1000, rel=.01)


def test_all_parameters_fixed():
    ppm = np.linspace(.95, 1.05, 101)
    values = [1., 1000., .005, .5]
    y = SignalModel.simulate(values, ppm)
    sp = Spectrum(pd.DataFrame({'ppm': ppm, 'intensity': y}))
    s = {'model': 'singlet', 'par': {
        key: {'ini': val, 'lb': val, 'ub': val}
        for key, val in zip(['x0', 'intensity', 'lw', 'gl'], values)
    }}
    sp.build_model({'S': s}, IoHandler.get_models())
    sp.fit()
    np.testing.assert_array_equal(sp.params['opt'], values)
    assert sp.params['opt_sd'].isna().all()


def test_portable_process_pickle(fitted):
    process = fitted
    # The in-memory SciPy OptimizeResult still has the operator.
    assert 'hess_inv' in process.current_spectrum.fit_results
    process.save_process_to_file()
    output = Path(process.output_res_path, 'results', 'fit.pkl')
    assert 'hess_inv' in process.current_spectrum.fit_results
    recovered = Process.load_process_from_file(output)
    assert 'hess_inv' not in recovered.current_spectrum.fit_results
    pd.testing.assert_frame_equal(recovered.current_spectrum.params,
                                  process.current_spectrum.params)
    np.testing.assert_array_equal(recovered.current_spectrum.fit_results.best_fit,
                                  process.current_spectrum.fit_results.best_fit)


def test_known_legacy_hessian_migration(fitted, tmp_path):
    process = fitted
    output = tmp_path / 'old.pkl'
    # Recreate the legacy serialization path, including the private Hessian.
    with output.open('wb') as stream:
        pickle.dump(process, stream)
    # Force the exact known SciPy mismatch on both test stacks.
    with patch('multinmrfit.base.process.pd.read_pickle', side_effect=KeyError('_xp')):
        recovered = Process.load_process_from_file(output)
    assert 'hess_inv' not in recovered.current_spectrum.fit_results
    pd.testing.assert_frame_equal(recovered.current_spectrum.params,
                                  process.current_spectrum.params)
    # An unrelated error must not trigger the legacy fallback.
    with patch('multinmrfit.base.process.pd.read_pickle', side_effect=KeyError('other')):
        with pytest.raises(KeyError, match='other'):
            Process.load_process_from_file(output)
