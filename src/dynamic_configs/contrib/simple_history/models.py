"""Record ``Config``'s history with django-simple-history, keeping the historical model in this app."""

import simple_history
from django.db import models
from simple_history.models import HistoricalRecords

from dynamic_configs.models import Config


class ConfigHistoricalRecords(HistoricalRecords):
    """The config history's records, indexed on ``history_date`` alone whatever ``SIMPLE_HISTORY_DATE_INDEX`` is.

    The shipped migrations create that index, so they match the model in every project.
    """

    _date_indexing = True


# A change reason of any length, whatever SIMPLE_HISTORY_HISTORY_CHANGE_REASON_USE_TEXT_FIELD is, so the shipped
# migrations match the model in every project.
simple_history.register(
    Config,
    app="dynamic_configs.contrib.simple_history",
    records_class=ConfigHistoricalRecords,
    history_change_reason_field=models.TextField(null=True),
)
