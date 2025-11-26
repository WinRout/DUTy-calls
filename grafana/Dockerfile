FROM grafana/grafana:12.3

# Switch to root to install packages
USER root

# Install Infinity Data Source plugin (ID: yesoreyeram-infinity-datasource)
RUN grafana-cli plugins install yesoreyeram-infinity-datasource

# Switch back to the default grafana user
USER grafana