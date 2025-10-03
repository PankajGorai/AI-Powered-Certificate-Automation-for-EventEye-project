CREATE TABLE participants (
   
    id SERIAL PRIMARY KEY,
    
    -- Event and Basic Data
    event_id INT NOT NULL,
    event_title VARCHAR(255) NOT NULL,
    raw_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,

    -- AI and Generation Data
    cleaned_name VARCHAR(255) NULL,           
    is_flagged_ai BOOLEAN DEFAULT FALSE,      
    certificate_id UUID UNIQUE,               

    -- Tracking and Delivery
    delivery_status VARCHAR(50) DEFAULT 'Pending', 
    generated_pdf_url TEXT NULL,              
    
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE validation_queue (
    id SERIAL PRIMARY KEY,
    
   
    participant_fk_id INT NOT NULL REFERENCES participants(id) ON DELETE CASCADE,
    
    -- AI Information
    suggested_name VARCHAR(255) NULL,   
    
    -- Organizer Action Status
    status VARCHAR(50) DEFAULT 'Pending', 
    
    
    UNIQUE (participant_fk_id)
);

CREATE TABLE verification_logs (
    id SERIAL PRIMARY KEY,
    
   
    certificate_fk_id UUID NOT NULL,
    
    -- Verification Details
    scanned_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(45) NULL,        
    user_agent TEXT NULL,               

    -- Security Enhancement: 
    FOREIGN KEY (certificate_fk_id) REFERENCES participants(certificate_id)
);