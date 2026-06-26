#!/bin/bash
set -ex

# Bootstrap EKS node with additional configurations
/etc/eks/bootstrap.sh ${cluster_name} \
  --b64-cluster-ca ${cluster_ca} \
  --apiserver-endpoint ${cluster_endpoint}

# Install CloudWatch agent (optional, based on monitoring requirements)
# wget https://s3.amazonaws.com/amazoncloudwatch-agent/linux/amd64/latest/AmazonCloudWatchAgent.zip
# unzip AmazonCloudWatchAgent.zip
# ./install.sh
