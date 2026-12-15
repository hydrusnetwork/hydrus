#!/bin/python

import argparse
import json

TAGS = [
    "solo",
    "red_hair",
    "white_skin",
    "business_suit",
    "skirt",
    "blouse",
]

def main() -> None:
    
    parser = argparse.ArgumentParser()
    parser.add_argument( "file_id", type = int )
    
    args = parser.parse_args()
    
    import time
    time.sleep( 2 )
    
    print(
        json.dumps(
            {
                "tags" : TAGS + [ str( args.file_id ) ],
                "desired_url" : "https://somebooru.com/123456",
                "source_url" : "https://bixiv.net/987654",
                "notes" : {
                    "test" : "this is a test note",
                    "test2" : "this is a second test note",
                },
                "md5" : "0123456789abcdef0123",
                "time" : int( time.time() ) - ( 86400 * 7 ),
            }
        )
    )
    

if __name__ == "__main__":
    
    main()
    
