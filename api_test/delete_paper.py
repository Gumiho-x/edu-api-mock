import requests
from Project_Address import delete_paper_url

def delete_paper(paperID, token):

    response = requests.delete(
        delete_paper_url + str(paperID),
        headers = {
            "Authorization": token
        }
    )

    return response