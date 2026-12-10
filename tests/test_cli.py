import os
import sys
import tempfile
from unittest import mock

from vipaccess import __main__ as cli
from vipaccess.patharg import PathType
from vipaccess.provision import generate_otp_uri

SECRET = 'LJYWKRGZO5TV2IQSD434O5RWELYBGXDJ'


def run(*arguments):
    '''Run the CLI and return its exit code (None on success).'''
    with mock.patch.object(sys, 'argv', ['vipaccess'] + list(arguments)):
        try:
            return cli.main()
        except SystemExit as exit:
            return exit.code


def test_show_tolerates_blank_lines_in_dotfile():
    with tempfile.NamedTemporaryFile('w', suffix='.vipaccess') as dotfile:
        dotfile.write('version 1\nsecret %s\n\nid SYMC1\n' % SECRET)
        dotfile.flush()
        assert run('show', '-f', dotfile.name) is None


def test_check_exits_nonzero_when_token_is_rejected():
    with mock.patch.object(cli.vp, 'check_token', return_value=False):
        assert run('check', '-s', SECRET, '-I', 'SYMC1') == 2


def test_provision_reports_non_xml_response():
    response = mock.Mock(content=b'<html>Service Unavailable', status_code=503)
    with mock.patch.object(cli.vp, 'get_provisioning_response', return_value=response):
        assert run('provision', '-p') == 2


def test_provision_reports_single_argument_error():
    with mock.patch.object(cli.vp, 'get_provisioning_response'), \
         mock.patch.object(cli.vp, 'get_token_from_response', side_effect=RuntimeError('unknown algorithm')):
        assert run('provision', '-p') == 2


def test_provision_rejects_clock_behind_server():
    token = {'timeskew': -20, 'period': 30, 'iv': b'', 'cipher': b'', 'id': 'SYMC1'}
    with mock.patch.multiple(cli.vp, get_provisioning_response=mock.DEFAULT,
                             get_token_from_response=mock.Mock(return_value=token),
                             decrypt_key=mock.Mock(return_value=b'k' * 20),
                             check_token=mock.Mock(return_value=True)):
        assert run('provision', '-p') == 2


def test_uri_includes_non_default_algorithm():
    uri = generate_otp_uri({'id': 'SYMC1', 'algorithm': 'sha256', 'period': 30}, b'k' * 20)
    assert 'algorithm=SHA256' in uri


def test_path_type_accepts_symlink():
    directory = tempfile.mkdtemp()
    link = os.path.join(directory, 'link')
    os.symlink(directory, link)
    try:
        assert PathType(type='symlink')(link) == link
    finally:
        os.remove(link)
        os.rmdir(directory)
