#
# Copyright 2022 Red Hat, Inc
#
# Licensed under the Apache License, Version 2.0 (the "License"); you may
# not use this file except in compliance with the License. You may obtain
# a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
# License for the specific language governing permissions and limitations
# under the License.
"""Tests for ceilometer/polling/prom_exporter.py"""

import copy
import ssl
from unittest import mock
from unittest.mock import call

from ceilometer.polling import manager
from ceilometer.polling import prom_exporter
from ceilometer import service
from ceilometer.tests import base


COUNTER_SOURCE = 'testsource'


class TestPromExporter(base.BaseTestCase):
    test_disk_latency = [
        {
            'source': 'openstack',
            'counter_name': 'disk.device.read.latency',
            'counter_type': 'cumulative',
            'counter_unit': 'ns',
            'counter_volume': 132128682,
            'user_id': '6e7d71415cd5401cbe103829c9c5dec2',
            'user_name': None,
            'project_id': 'd965489b7f894cbda89cd2e25bfd85a0',
            'project_name': None,
            'resource_id': 'e536fff6-b20d-4aa5-ac2f-d15ac8b3af63-vda',
            'timestamp': '2024-06-20T09:32:36.521082',
            'resource_metadata': {
                'display_name': 'myserver',
                'name': 'instance-00000002',
                'instance_id': 'e536fff6-b20d-4aa5-ac2f-d15ac8b3af63',
                'instance_type': 'tiny',
                'host': 'e0d297f5df3b62ec73c8d42b',
                'instance_host': 'devstack',
                'flavor': {
                    'id': '4af9ac72-5787-4f86-8644-0faa87ce7c83',
                    'name': 'tiny',
                    'vcpus': 1,
                    'ram': 512,
                    'disk': 1,
                    'ephemeral': 0,
                    'swap': 0
                },
                'status': 'active',
                'state': 'running',
                'task_state': '',
                'image': {
                    'id': '71860ed5-f66d-43e0-9514-f1d188106284'
                },
                'image_ref': '71860ed5-f66d-43e0-9514-f1d188106284',
                'image_ref_url': None,
                'architecture': 'x86_64',
                'os_type': 'hvm',
                'vcpus': 1,
                'memory_mb': 512,
                'disk_gb': 1,
                'ephemeral_gb': 0,
                'root_gb': 1,
                'disk_name': 'vda',
                'user_metadata': {
                    'custom_label': 'custom value'
                }
            },
            'message_id': '078029c7-2ee8-11ef-a915-bd45e2085de3',
            'monotonic_time': 1819980.112406547,
            'message_signature': 'f8d9a411b0cd0cb0d34e83'
        },
        {
            'source': 'openstack',
            'counter_name': 'disk.device.read.latency',
            'counter_type': 'cumulative',
            'counter_unit': 'ns',
            'counter_volume': 232128754,
            'user_id': '6e7d71415cd5401cbe103829c9c5dec2',
            'user_name': None,
            'project_id': 'd965489b7f894cbda89cd2e25bfd85a0',
            'project_name': None,
            'resource_id': 'e536fff6-b20d-4aa5-ac2f-d15ac8b3af63-vda',
            'timestamp': '2024-06-20T09:32:46.521082',
            'resource_metadata': {
                'display_name': 'myserver',
                'name': 'instance-00000002',
                'instance_id': 'e536fff6-b20d-4aa5-ac2f-d15ac8b3af63',
                'instance_type': 'tiny',
                'host': 'e0d297f5df3b62ec73c8d42b',
                'instance_host': 'devstack',
                'flavor': {
                    'id': '4af9ac72-5787-4f86-8644-0faa87ce7c83',
                    'name': 'tiny',
                    'vcpus': 1,
                    'ram': 512,
                    'disk': 1,
                    'ephemeral': 0,
                    'swap': 0
                },
                'status': 'active',
                'state': 'running',
                'task_state': '',
                'image': {
                    'id': '71860ed5-f66d-43e0-9514-f1d188106284'
                },
                'image_ref': '71860ed5-f66d-43e0-9514-f1d188106284',
                'image_ref_url': None,
                'architecture': 'x86_64',
                'os_type': 'hvm',
                'vcpus': 1,
                'memory_mb': 512,
                'disk_gb': 1,
                'ephemeral_gb': 0,
                'root_gb': 1,
                'disk_name': 'vda',
                'user_metadata': {
                    'custom_label': 'custom value'
                }
            },
            'message_id': '078029c7-2ee8-11ef-a915-bd45e2085de4',
            'monotonic_time': 1819990.112406547,
            'message_signature': 'f8d9a411b0cd0cb0d34e84'
        }
    ]

    test_memory_usage = [
        {
            'source': 'openstack',
            'counter_name': 'memory.usage',
            'counter_type': 'gauge',
            'counter_unit': 'MiB',
            'counter_volume': 37.98046875,
            'user_id': '6e7d71415cd5401cbe103829c9c5dec2',
            'user_name': None,
            'project_id': 'd965489b7f894cbda89cd2e25bfd85a0',
            'project_name': None,
            'resource_id': 'e536fff6-b20d-4aa5-ac2f-d15ac8b3af63',
            'timestamp': '2024-06-20T09:32:36.515823',
            'resource_metadata': {
                'display_name': 'myserver',
                'name': 'instance-00000002',
                'instance_id': 'e536fff6-b20d-4aa5-ac2f-d15ac8b3af63',
                'instance_type': 'tiny',
                'host': 'e0d297f5df3b62ec73c8d42b',
                'instance_host': 'devstack',
                'flavor': {
                    'id': '4af9ac72-5787-4f86-8644-0faa87ce7c83',
                    'name': 'tiny',
                    'vcpus': 1,
                    'ram': 512,
                    'disk': 1,
                    'ephemeral': 0,
                    'swap': 0
                },
                'status': 'active',
                'state': 'running',
                'task_state': '',
                'image': {
                    'id': '71860ed5-f66d-43e0-9514-f1d188106284'
                },
                'image_ref': '71860ed5-f66d-43e0-9514-f1d188106284',
                'image_ref_url': None,
                'architecture': 'x86_64',
                'os_type': 'hvm',
                'vcpus': 1,
                'memory_mb': 512,
                'disk_gb': 1,
                'ephemeral_gb': 0,
                'root_gb': 1
            },
            'message_id': '078029bf-2ee8-11ef-a915-bd45e2085de3',
            'monotonic_time': 1819980.131767362,
            'message_signature': 'f8d9a411b0cd0cb0d34e83'
        }
    ]

    test_image_size = [
        {
            'source': 'openstack',
            'counter_name': 'image.size',
            'counter_type': 'gauge',
            'counter_unit': 'B',
            'counter_volume': 16344576,
            'user_id': None,
            'user_name': None,
            'project_id': 'd965489b7f894cbda89cd2e25bfd85a0',
            'project_name': None,
            'resource_id': 'f9276c96-8a12-432b-96a1-559d70715f97',
            'timestamp': '2024-06-20T09:40:17.118871',
            'resource_metadata': {
                'status': 'active',
                'visibility': 'public',
                'name': 'cirros2',
                'container_format': 'bare',
                'created_at': '2024-05-30T11:38:52Z',
                'disk_format': 'qcow2',
                'updated_at': '2024-05-30T11:38:52Z',
                'min_disk': 0,
                'protected': False,
                'checksum': '7734eb3945297adc90ddc6cebe8bb082',
                'min_ram': 0,
                'tags': [],
                'virtual_size': 117440512,
                'user_metadata': {
                    'server_group': 'server_group123'
                }
            },
            'message_id': '19f8f78a-2ee9-11ef-a95f-bd45e2085de3',
            'monotonic_time': None,
            'message_signature': 'f8d9a411b0cd0cb0d34e83'
        }
    ]

    test_image_size_queued = [
        {
            'source': 'openstack',
            'counter_name': 'image.size',
            'counter_type': 'gauge',
            'counter_unit': 'B',
            'counter_volume': None,
            'user_id': None,
            'user_name': None,
            'project_id': 'abd178778aa64cba96e1397475a2c0ed',
            'project_name': None,
            'resource_id': '62bd7745-db96-4274-9966-405d314e364b',
            'timestamp': '2026-07-15T20:01:56.000000',
            'resource_metadata': {
                'status': 'queued',
                'visibility': 'shared',
                'name': 'cirros_queued_image',
                'container_format': 'bare',
                'created_at': '2026-07-15T20:01:24Z',
                'disk_format': 'qcow2',
                'updated_at': '2026-07-15T20:01:56Z',
                'min_disk': 1,
                'is_protected': False,
                'checksum': None,
                'min_ram': 1,
                'tags': [],
                'virtual_size': None
            },
            'message_id': '19f8f78a-2ee9-11ef-a95f-bd45e2085de4',
            'monotonic_time': None,
            'message_signature': 'f8d9a411b0cd0cb0d34e83'
        },
        {
            'source': 'openstack',
            'counter_name': 'image.size',
            'counter_type': 'gauge',
            'counter_unit': 'B',
            'counter_volume': 21692416,
            'user_id': None,
            'user_name': None,
            'project_id': 'abd178778aa64cba96e1397475a2c0ed',
            'project_name': None,
            'resource_id': '73278fe8-de27-43ca-956e-f450b2d14bad',
            'timestamp': '2026-07-13T21:43:17.000000',
            'resource_metadata': {
                'status': 'active',
                'visibility': 'shared',
                'name': 'cirros',
                'container_format': 'bare',
                'created_at': '2026-07-13T21:43:16Z',
                'disk_format': 'qcow2',
                'updated_at': '2026-07-13T21:43:17Z',
                'min_disk': 0,
                'is_protected': False,
                'checksum': '87617e24a5e30cb3b87fda8c0764838f',
                'min_ram': 0,
                'tags': [],
                'virtual_size': 117440512
            },
            'message_id': '19f8f78a-2ee9-11ef-a95f-bd45e2085de5',
            'monotonic_time': None,
            'message_signature': 'f8d9a411b0cd0cb0d34e83'
        }
    ]

    @mock.patch('ceilometer.polling.prom_exporter.export')
    def test_prom_disabled(self, export):
        CONF = service.prepare_service([], [])
        manager.AgentManager(0, CONF)

        export.assert_not_called()

    @mock.patch('ceilometer.polling.prom_exporter.export')
    def test_export_called(self, export):
        CONF = service.prepare_service([], [])
        CONF.set_override('enable_prometheus_exporter', True, group='polling')
        CONF.set_override('prometheus_listen_addresses', [
            '127.0.0.1:9101',
            '127.0.0.1:9102',
            '[::1]:9103',
            'localhost:9104',
        ], group='polling')
        manager.AgentManager(0, CONF)

        export.assert_has_calls([
            call('127.0.0.1', 9101, None, None, None, None, None),
            call('127.0.0.1', 9102, None, None, None, None, None),
            call('::1', 9103, None, None, None, None, None),
            call('localhost', 9104, None, None, None, None, None),
        ])

    @mock.patch('ceilometer.polling.prom_exporter.export')
    def test_export_called_tls_disabled(self, export):
        CONF = service.prepare_service([], [])
        CONF.set_override('enable_prometheus_exporter', True, group='polling')
        CONF.set_override('prometheus_tls_enable', False, group='polling')
        CONF.set_override('prometheus_tls_certfile', "cert.pem",
                          group='polling')
        CONF.set_override('prometheus_listen_addresses', [
            '127.0.0.1:9101',
            '127.0.0.1:9102',
            '[::1]:9103',
            'localhost:9104',
        ], group='polling')
        manager.AgentManager(0, CONF)

        export.assert_has_calls([
            call('127.0.0.1', 9101, None, None, None, None, None),
            call('127.0.0.1', 9102, None, None, None, None, None),
            call('::1', 9103, None, None, None, None, None),
            call('localhost', 9104, None, None, None, None, None),
        ])

    @mock.patch('ceilometer.polling.prom_exporter.export')
    def test_export_called_with_tls(self, export):
        CONF = service.prepare_service([], [])
        CONF.set_override('enable_prometheus_exporter', True, group='polling')
        CONF.set_override('prometheus_listen_addresses', [
            '127.0.0.1:9101',
            '127.0.0.1:9102',
            '[::1]:9103',
            'localhost:9104',
        ], group='polling')
        CONF.set_override('prometheus_tls_enable', True, group='polling')
        CONF.set_override('prometheus_tls_certfile', "cert.pem",
                          group='polling')
        CONF.set_override('prometheus_tls_keyfile', "key.pem",
                          group='polling')
        manager.AgentManager(0, CONF)

        export.assert_has_calls([
            call('127.0.0.1', 9101, "cert.pem", "key.pem", None,
                 '1.3', '1.3'),
            call('127.0.0.1', 9102, "cert.pem", "key.pem", None,
                 '1.3', '1.3'),
            call('::1', 9103, "cert.pem", "key.pem", None, '1.3', '1.3'),
            call('localhost', 9104, "cert.pem", "key.pem", None,
                 '1.3', '1.3'),
        ])

    @mock.patch('ceilometer.polling.prom_exporter.export')
    def test_export_called_with_mtls(self, export):
        CONF = service.prepare_service([], [])
        CONF.set_override('enable_prometheus_exporter', True, group='polling')
        CONF.set_override('prometheus_listen_addresses', [
            '127.0.0.1:9101',
            '127.0.0.1:9102',
            '[::1]:9103',
            'localhost:9104',
        ], group='polling')
        CONF.set_override('prometheus_tls_enable', True, group='polling')
        CONF.set_override('prometheus_tls_certfile', "cert.pem",
                          group='polling')
        CONF.set_override('prometheus_tls_keyfile', "key.pem",
                          group='polling')
        CONF.set_override('prometheus_tls_client_ca', "ca.pem",
                          group='polling')
        manager.AgentManager(0, CONF)

        export.assert_has_calls([
            call('127.0.0.1', 9101, "cert.pem", "key.pem", "ca.pem",
                 '1.3', '1.3'),
            call('127.0.0.1', 9102, "cert.pem", "key.pem", "ca.pem",
                 '1.3', '1.3'),
            call('::1', 9103, "cert.pem", "key.pem", "ca.pem",
                 '1.3', '1.3'),
            call('localhost', 9104, "cert.pem", "key.pem", "ca.pem",
                 '1.3', '1.3'),
        ])

    @mock.patch('ceilometer.polling.prom_exporter.export')
    def test_export_called_with_tls_versions(self, export):
        CONF = service.prepare_service([], [])
        CONF.set_override('enable_prometheus_exporter', True, group='polling')
        CONF.set_override('prometheus_listen_addresses',
                          ['127.0.0.1:9101'], group='polling')
        CONF.set_override('prometheus_tls_enable', True, group='polling')
        CONF.set_override('prometheus_tls_certfile', "cert.pem",
                          group='polling')
        CONF.set_override('prometheus_tls_keyfile', "key.pem",
                          group='polling')
        CONF.set_override('prometheus_tls_min_version', '1.2',
                          group='polling')
        CONF.set_override('prometheus_tls_max_version', '1.3',
                          group='polling')
        manager.AgentManager(0, CONF)

        export.assert_called_once_with('127.0.0.1', 9101, "cert.pem",
                                       "key.pem", None, '1.2', '1.3')

    @mock.patch('ceilometer.polling.prom_exporter.export')
    def test_export_ignores_tls_versions_without_tls(self, export):
        CONF = service.prepare_service([], [])
        CONF.set_override('enable_prometheus_exporter', True, group='polling')
        CONF.set_override('prometheus_listen_addresses',
                          ['127.0.0.1:9101'], group='polling')
        CONF.set_override('prometheus_tls_enable', False, group='polling')
        manager.AgentManager(0, CONF)

        export.assert_called_once_with('127.0.0.1', 9101, None, None, None,
                                       None, None)

    def test_export_fails_if_min_version_greater_than_max(self):
        CONF = service.prepare_service([], [])
        CONF.set_override('enable_prometheus_exporter', True, group='polling')
        CONF.set_override('prometheus_listen_addresses',
                          ['127.0.0.1:9101'], group='polling')
        CONF.set_override('prometheus_tls_enable', True, group='polling')
        CONF.set_override('prometheus_tls_certfile', "cert.pem",
                          group='polling')
        CONF.set_override('prometheus_tls_keyfile', "key.pem",
                          group='polling')
        CONF.set_override('prometheus_tls_min_version', '1.3',
                          group='polling')
        CONF.set_override('prometheus_tls_max_version', '1.2',
                          group='polling')
        self.assertRaises(ValueError, manager.AgentManager, 0, CONF)

    @mock.patch('ceilometer.polling.prom_exporter.export')
    def test_export_fails_if_incomplete_tls(self, export):
        CONF = service.prepare_service([], [])
        CONF.set_override('enable_prometheus_exporter', True, group='polling')
        CONF.set_override('prometheus_listen_addresses',
                          ['127.0.0.1:9101'], group='polling')
        CONF.set_override('prometheus_tls_enable', True, group='polling')
        CONF.set_override('prometheus_tls_certfile', "cert.pem",
                          group='polling')
        # prometheus_tls_keyfile defaults to None (missing key)
        self.assertRaises(ValueError, manager.AgentManager, 0, CONF)

    @mock.patch('ceilometer.polling.prom_exporter.export')
    def test_export_fails_if_client_ca_without_tls(self, export):
        CONF = service.prepare_service([], [])
        CONF.set_override('enable_prometheus_exporter', True, group='polling')
        CONF.set_override('prometheus_listen_addresses',
                          ['127.0.0.1:9101'], group='polling')
        # TLS is not enabled, but a client CA is set: this must fail loudly
        # so mTLS is never silently dropped.
        CONF.set_override('prometheus_tls_enable', False, group='polling')
        CONF.set_override('prometheus_tls_client_ca', "ca.pem",
                          group='polling')
        self.assertRaises(ValueError, manager.AgentManager, 0, CONF)

    @mock.patch('ceilometer.polling.prom_exporter.prom.start_http_server')
    def test_export_forwards_mtls_params(self, start_http_server):
        prom_exporter.export('127.0.0.1', 9101, 'cert.pem', 'key.pem',
                             'ca.pem')
        start_http_server.assert_called_once_with(
            port=9101,
            addr='127.0.0.1',
            registry=prom_exporter.CEILOMETER_REGISTRY,
            certfile='cert.pem',
            keyfile='key.pem',
            client_cafile='ca.pem',
            client_auth_required=True,
            tls_min_version=None,
            tls_max_version=None)

    @mock.patch('ceilometer.polling.prom_exporter.prom.start_http_server')
    def test_export_without_client_ca_disables_client_auth(self,
                                                           start_http_server):
        prom_exporter.export('127.0.0.1', 9101, 'cert.pem', 'key.pem')
        start_http_server.assert_called_once_with(
            port=9101,
            addr='127.0.0.1',
            registry=prom_exporter.CEILOMETER_REGISTRY,
            certfile='cert.pem',
            keyfile='key.pem',
            client_cafile=None,
            client_auth_required=False,
            tls_min_version=None,
            tls_max_version=None)

    @mock.patch('ceilometer.polling.prom_exporter.prom.start_http_server')
    def test_export_maps_tls_versions(self, start_http_server):
        prom_exporter.export('127.0.0.1', 9101, 'cert.pem', 'key.pem',
                             None, '1.2', '1.3')
        start_http_server.assert_called_once_with(
            port=9101,
            addr='127.0.0.1',
            registry=prom_exporter.CEILOMETER_REGISTRY,
            certfile='cert.pem',
            keyfile='key.pem',
            client_cafile=None,
            client_auth_required=False,
            tls_min_version=ssl.TLSVersion.TLSv1_2,
            tls_max_version=ssl.TLSVersion.TLSv1_3)

    def test_collect_metrics(self):
        prom_exporter.collect_metrics(self.test_image_size)
        sample_dict_1 = {'counter': 'image.size',
                         'image': 'f9276c96-8a12-432b-96a1-559d70715f97',
                         'project': 'd965489b7f894cbda89cd2e25bfd85a0',
                         'publisher': 'ceilometer',
                         'resource': 'f9276c96-8a12-432b-96a1-559d70715f97',
                         'resource_name': 'cirros2',
                         'type': 'size',
                         'unit': 'B',
                         'server_group': 'server_group123'}
        self.assertEqual(16344576,
                         prom_exporter.CEILOMETER_REGISTRY.
                         get_sample_value('ceilometer_image_size',
                                          sample_dict_1))

        prom_exporter.collect_metrics(self.test_memory_usage)
        sample_dict_2 = {'counter': 'memory.usage',
                         'memory': 'e536fff6-b20d-4aa5-ac2f-d15ac8b3af63',
                         'project': 'd965489b7f894cbda89cd2e25bfd85a0',
                         'publisher': 'ceilometer',
                         'resource': 'e536fff6-b20d-4aa5-ac2f-d15ac8b3af63',
                         'resource_name': 'myserver:instance-00000002',
                         'type': 'usage',
                         'unit': 'MiB',
                         'user': '6e7d71415cd5401cbe103829c9c5dec2',
                         'vm_instance': 'e0d297f5df3b62ec73c8d42b',
                         'server_group': 'none',
                         'flavor_id': '4af9ac72-5787-4f86-8644-0faa87ce7c83',
                         'flavor_name': 'tiny'}
        self.assertEqual(37.98046875,
                         prom_exporter.CEILOMETER_REGISTRY.
                         get_sample_value('ceilometer_memory_usage',
                                          sample_dict_2))

        prom_exporter.collect_metrics(self.test_disk_latency)
        sample_dict_3 = {'counter': 'disk.device.read.latency',
                         'disk': 'read',
                         'project': 'd965489b7f894cbda89cd2e25bfd85a0',
                         'publisher': 'ceilometer',
                         'resource':
                         'e536fff6-b20d-4aa5-ac2f-d15ac8b3af63-vda',
                         'resource_name': 'myserver:instance-00000002',
                         'type': 'device',
                         'unit': 'ns',
                         'user': '6e7d71415cd5401cbe103829c9c5dec2',
                         'vm_instance': 'e0d297f5df3b62ec73c8d42b',
                         'server_group': 'none',
                         'flavor_id': '4af9ac72-5787-4f86-8644-0faa87ce7c83',
                         'flavor_name': 'tiny'}
        # The value has to be of the second sample, as this is now a Gauge
        self.assertEqual(232128754,
                         prom_exporter.CEILOMETER_REGISTRY.
                         get_sample_value(
                             'ceilometer_disk_device_read_latency',
                             sample_dict_3))

    @mock.patch.object(prom_exporter.LOG, 'warning')
    def test_collect_metrics_null_counter_volume(self, mock_warning):
        prom_exporter.collect_metrics(self.test_image_size_queued)

        image_size_series = {}
        for metric in prom_exporter.CEILOMETER_REGISTRY.collect():
            if metric.name == 'ceilometer_image_size':
                for sample in metric.samples:
                    resource_id = sample.labels['resource']
                    image_size_series[resource_id] = sample.value

        queued_image_id = '62bd7745-db96-4274-9966-405d314e364b'
        self.assertNotIn(queued_image_id,
                         image_size_series)

        active_image_id = '73278fe8-de27-43ca-956e-f450b2d14bad'
        self.assertIn(active_image_id,
                      image_size_series)
        self.assertEqual(
            21692416,
            image_size_series[active_image_id])

        mock_warning.assert_called_once_with(
            "Skipping sample for metric %s with no "
            "counter_volume (resource: %s).",
            'ceilometer_image_size', queued_image_id)

    def test_gen_labels(self):
        slabels1 = dict(keys=[], values=[])
        slabels1['keys'] = ['disk', 'publisher', 'type', 'counter',
                            'project', 'user', 'unit', 'resource',
                            'vm_instance', 'resource_name',
                            'server_group', 'flavor_id', 'flavor_name']
        slabels1['values'] = ['read', 'ceilometer', 'device',
                              'disk.device.read.latency',
                              'd965489b7f894cbda89cd2e25bfd85a0',
                              '6e7d71415cd5401cbe103829c9c5dec2',
                              'ns',
                              'e536fff6-b20d-4aa5-ac2f-d15ac8b3af63-vda',
                              'e0d297f5df3b62ec73c8d42b',
                              'myserver:instance-00000002', 'none',
                              '4af9ac72-5787-4f86-8644-0faa87ce7c83',
                              'tiny']
        label1 = prom_exporter._gen_labels(self.test_disk_latency[0])
        self.assertDictEqual(label1, slabels1)

        slabels2 = dict(keys=[], values=[])
        slabels2['keys'] = ['memory', 'publisher', 'type', 'counter',
                            'project', 'user', 'unit', 'resource',
                            'vm_instance', 'resource_name',
                            'server_group', 'flavor_id', 'flavor_name']
        slabels2['values'] = ['e536fff6-b20d-4aa5-ac2f-d15ac8b3af63',
                              'ceilometer', 'usage', 'memory.usage',
                              'd965489b7f894cbda89cd2e25bfd85a0',
                              '6e7d71415cd5401cbe103829c9c5dec2', 'MiB',
                              'e536fff6-b20d-4aa5-ac2f-d15ac8b3af63',
                              'e0d297f5df3b62ec73c8d42b',
                              'myserver:instance-00000002', 'none',
                              '4af9ac72-5787-4f86-8644-0faa87ce7c83',
                              'tiny']
        label2 = prom_exporter._gen_labels(self.test_memory_usage[0])
        self.assertDictEqual(label2, slabels2)

        slabels3 = dict(keys=[], values=[])
        slabels3['keys'] = ['image', 'publisher', 'type', 'counter',
                            'project', 'unit', 'resource',
                            'resource_name', 'server_group']
        slabels3['values'] = ['f9276c96-8a12-432b-96a1-559d70715f97',
                              'ceilometer', 'size', 'image.size',
                              'd965489b7f894cbda89cd2e25bfd85a0', 'B',
                              'f9276c96-8a12-432b-96a1-559d70715f97',
                              'cirros2', 'server_group123']
        label3 = prom_exporter._gen_labels(self.test_image_size[0])
        self.assertDictEqual(label3, slabels3)

    def test_gen_labels_identity_names(self):
        sample = copy.deepcopy(self.test_image_size[0])
        sample['project_name'] = 'admin'
        sample['domain_id'] = 'default'
        sample['domain_name'] = 'Default'

        labels = prom_exporter._gen_labels(sample)

        self.assertEqual(
            ['image', 'publisher', 'type', 'counter', 'project',
             'project_name', 'domain', 'domain_name', 'unit', 'resource',
             'resource_name', 'server_group'],
            labels['keys'])
        self.assertEqual('admin', labels['values'][5])
        self.assertEqual('default', labels['values'][6])
        self.assertEqual('Default', labels['values'][7])

    def test_gen_labels_gpu(self):
        gpu_sample = {
            'counter_name': 'gpu.memory.used',
            'counter_unit': 'MiB',
            'counter_volume': 1024,
            'user_id': None,
            'project_id': None,
            'resource_id': 'GPU-12345678-1234-1234-1234-123456789abc',
            'resource_metadata': {
                'gpu_id': 'GPU-12345678-1234-1234-1234-123456789abc',
                'gpu_name': 'NVIDIA A100',
                'host': 'compute-0',
            },
        }
        labels = prom_exporter._gen_labels(gpu_sample)
        self.assertEqual(['publisher', 'type', 'counter', 'unit',
                          'resource', 'vm_instance', 'gpu', 'gpu_name',
                          'server_group'], labels['keys'])
        found = dict(zip(labels['keys'], labels['values']))
        self.assertEqual('GPU-12345678-1234-1234-1234-123456789abc',
                         found['gpu'])

    def test_gen_labels_vgpu(self):
        vgpu_sample = {
            'counter_name': 'vgpu.utilization',
            'counter_unit': '%',
            'counter_volume': 75,
            'user_id': '6e7d71415cd5401cbe103829c9c5dec2',
            'project_id': 'd965489b7f894cbda89cd2e25bfd85a0',
            'resource_id': 'e536fff6-b20d-4aa5-ac2f-d15ac8b3af63-'
                           'c3d4e5f6-a7b8-9012-cdef-123456789012',
            'resource_metadata': {
                'host': 'e0d297f5df3b62ec73c8d42b',
                'mdev_id': 'c3d4e5f6-a7b8-9012-cdef-123456789012',
                'gpu_id': 'GPU-12345678-1234-1234-1234-123456789abc',
                'vgpu_id': 'vgpu-11111111-1111-1111-1111-111111111111',
            },
        }
        labels = prom_exporter._gen_labels(vgpu_sample)
        self.assertEqual(['publisher', 'type', 'counter', 'project',
                          'user', 'unit', 'resource', 'vm_instance', 'gpu',
                          'vgpu', 'mdev', 'server_group'], labels['keys'])
        found = dict(zip(labels['keys'], labels['values']))
        self.assertEqual('GPU-12345678-1234-1234-1234-123456789abc',
                         found['gpu'])
        self.assertEqual('vgpu-11111111-1111-1111-1111-111111111111',
                         found['vgpu'])
        self.assertEqual('c3d4e5f6-a7b8-9012-cdef-123456789012',
                         found['mdev'])

    @mock.patch.object(prom_exporter.CEILOMETER_REGISTRY, 'unregister')
    def test_purge_stale_metrics_existing_metric(self, mock_unregister):
        mock_metric = mock.MagicMock()
        prom_exporter.CEILOMETER_REGISTRY._names_to_collectors = {
            'ceilometer_test_metric': mock_metric
        }

        prom_exporter.purge_stale_metrics('test.metric')

        mock_unregister.assert_called_once_with(mock_metric)

    @mock.patch.object(prom_exporter.CEILOMETER_REGISTRY, 'unregister')
    def test_purge_stale_metrics_no_existing_metric(self, mock_unregister):
        prom_exporter.CEILOMETER_REGISTRY._names_to_collectors = {}

        prom_exporter.purge_stale_metrics('nonexistent.metric')

        mock_unregister.assert_not_called()

    @mock.patch.object(prom_exporter.CEILOMETER_REGISTRY, 'unregister')
    def test_purge_stale_metrics_name_transformation(self, mock_unregister):
        mock_metric = mock.MagicMock()
        prom_exporter.CEILOMETER_REGISTRY._names_to_collectors = {
            'ceilometer_cpu_util': mock_metric
        }

        prom_exporter.purge_stale_metrics('cpu.util')

        mock_unregister.assert_called_once_with(mock_metric)
