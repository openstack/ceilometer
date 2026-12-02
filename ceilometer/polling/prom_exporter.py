#
# Copyright 2024 Juan Larriba
# Copyright 2024 Red Hat, Inc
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

import ssl

from oslo_log import log
import prometheus_client as prom

LOG = log.getLogger(__name__)

CEILOMETER_REGISTRY = prom.CollectorRegistry()

TLS_VERSIONS = {
    '1.2': ssl.TLSVersion.TLSv1_2,
    '1.3': ssl.TLSVersion.TLSv1_3,
}


def export(prom_iface, prom_port, tls_cert=None, tls_key=None,
           tls_client_ca=None, tls_min_version=None, tls_max_version=None):
    prom.start_http_server(port=prom_port,
                           addr=prom_iface,
                           registry=CEILOMETER_REGISTRY,
                           certfile=tls_cert,
                           keyfile=tls_key,
                           client_cafile=tls_client_ca,
                           client_auth_required=bool(tls_client_ca),
                           tls_min_version=TLS_VERSIONS.get(tls_min_version),
                           tls_max_version=TLS_VERSIONS.get(tls_max_version))


def collect_metrics(samples):
    for sample in samples:
        name = "ceilometer_" + sample['counter_name'].replace('.', '_')

        if sample['counter_volume'] is None:
            LOG.warning("Skipping sample for metric %s with no "
                        "counter_volume (resource: %s).",
                        name, sample.get('resource_id'))
            continue

        labels = _gen_labels(sample)

        metric = CEILOMETER_REGISTRY._names_to_collectors.get(name, None)

        if metric is None:
            metric = prom.Gauge(name=name, documentation="",
                                labelnames=labels['keys'],
                                registry=CEILOMETER_REGISTRY)
        metric.labels(*labels['values']).set(sample['counter_volume'])


def purge_stale_metrics(pollster):
    metric_cleared = False

    metric_name = "ceilometer_" + pollster.replace('.', '_')
    metric = CEILOMETER_REGISTRY._names_to_collectors.get(metric_name, None)
    if not metric_cleared:
        if metric:
            CEILOMETER_REGISTRY.unregister(metric)
            metric = None
        metric_cleared = True


def _gen_labels(sample):
    labels = dict(keys=[], values=[])
    cNameShards = sample['counter_name'].split(".")
    ctype = ''

    plugin = cNameShards[0]
    pluginVal = sample['resource_id']
    if len(cNameShards) > 2:
        pluginVal = cNameShards[2]

    if len(cNameShards) > 1:
        ctype = cNameShards[1]
    else:
        ctype = cNameShards[0]

    # GPU meters get their gpu and vgpu labels from the resource metadata
    # further down, otherwise they would end up holding the resource id or
    # things like gpu="used" for gpu.memory.used.
    if plugin not in ('gpu', 'vgpu'):
        labels['keys'].append(plugin)
        labels['values'].append(pluginVal)

    labels['keys'].append("publisher")
    labels['values'].append("ceilometer")

    labels['keys'].append("type")
    labels['values'].append(ctype)

    if sample.get('counter_name'):
        labels['keys'].append("counter")
        labels['values'].append(sample['counter_name'])

    identity_labels = (('project_id', 'project'),
                       ('project_name', 'project_name'),
                       ('domain_id', 'domain'),
                       ('domain_name', 'domain_name'),
                       ('user_id', 'user'),
                       ('user_name', 'user_name'))
    for field, label in identity_labels:
        if sample.get(field):
            labels['keys'].append(label)
            labels['values'].append(sample[field])

    if sample.get('counter_unit'):
        labels['keys'].append("unit")
        labels['values'].append(sample['counter_unit'])

    if sample.get('resource_id'):
        labels['keys'].append("resource")
        labels['values'].append(sample['resource_id'])

    if sample.get('resource_metadata'):
        resource_metadata = sample['resource_metadata']

        if resource_metadata.get('host'):
            labels['keys'].append("vm_instance")
            labels['values'].append(resource_metadata['host'])

        if resource_metadata.get('display_name'):
            value = resource_metadata['display_name']
            if resource_metadata.get('name'):
                value = ':'.join([value, resource_metadata['name']])
            labels['keys'].append("resource_name")
            labels['values'].append(value)
        elif resource_metadata.get('name'):
            labels['keys'].append("resource_name")
            labels['values'].append(resource_metadata['name'])

        for key, label in (('gpu_id', 'gpu'), ('vgpu_id', 'vgpu'),
                           ('mdev_id', 'mdev'), ('gpu_name', 'gpu_name')):
            if resource_metadata.get(key):
                labels['keys'].append(label)
                labels['values'].append(resource_metadata[key])

        # NOTE(jwysogla): The prometheus_client library doesn't support
        # variable count of labels for the same metric. That's why the
        # prometheus exporter cannot support custom metric labels added
        # with the --property metering.<label_key>=<label_value> when
        # creating a server. This still works with publishers though.
        # The "server_group" label is used for autoscaling and so it's
        # the only one getting parsed. To always have the same number
        # of labels, it's added to all metrics and where there isn't a
        # value defined, it's substituted with "none".
        user_metadata = resource_metadata.get('user_metadata', {})
        if user_metadata.get('server_group'):
            labels['keys'].append('server_group')
            labels['values'].append(user_metadata['server_group'])
        else:
            labels['keys'].append('server_group')
            labels['values'].append('none')
        if resource_metadata.get('alarm_state', '') != '':
            labels['keys'].append('state')
            labels['values'].append(resource_metadata['alarm_state'])

        # Add availability_zone for loadbalancer metrics
        if sample.get('counter_name', '').startswith('loadbalancer'):
            labels['keys'].append('availability_zone')
            az = resource_metadata.get('availability_zone')
            labels['values'].append(az if az else '')

        # Add binary, zone, status for volume service health metrics
        if sample.get('counter_name', '') == 'volume.service.health':
            for label in ('binary', 'zone', 'status'):
                value = resource_metadata.get(label, '')
                labels['keys'].append(label)
                labels['values'].append(value if value else '')

        if resource_metadata.get('flavor'):
            flavor = resource_metadata.get('flavor')
            if flavor.get('id'):
                labels['keys'].append("flavor_id")
                labels['values'].append(flavor['id'])
            if flavor.get('name'):
                labels['keys'].append("flavor_name")
                labels['values'].append(flavor['name'])

    return labels
