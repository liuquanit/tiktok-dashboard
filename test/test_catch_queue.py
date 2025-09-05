from impl.core import HttpClient


class CatchQueue:
    def __init__(self):
        self.http = HttpClient(timeout=10)

    def catch_queue(self,queue_name):
        json_data={'queue_name':queue_name}

        pass




if __name__ == '__main__':
    queueName='root.coati_ecom_dw'
    CatchQueue().catch_queue(queueName)

