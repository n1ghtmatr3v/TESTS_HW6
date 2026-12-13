from javaobj import JavaClass, JavaObject

from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client

IAuthorizationSource.ping
ApiClient.ping
Client.get_account_manager

descriptor = JavaClass()
descriptor.serialVersionUID
descriptor.flags
descriptor.fields_names
descriptor.fields_types
descriptor.superclass
wrapper = JavaObject()
wrapper.classdesc
